// Offline rasteriser for the campus vegetation. The source and the camera
// direction follow the engine convention (X right, Y up, +Z to the viewer).
// R stores the leaf/paperwood tone, G separates wood from leaf and variation,
// B records normal elevation, A is area coverage. No external graphics SDK.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>
#ifdef _WIN32
#include <io.h>
#include <fcntl.h>
#endif
using namespace std;
constexpr int supersample=3, size_px=128, grid=size_px*supersample;
constexpr float pi=3.141592653589793f;
struct Vertex{float x,y,z,nx,ny,nz,r,g,b,a,u,v;};
struct Pixel{uint8_t r,g,b,a;};
struct Point{float x,y,z;};
struct Result{float r,g,b,depth;};
Vertex blend(const Vertex& a,const Vertex& b,const Vertex& c,float x,float y,float z){
#define I(k) a.k*x+b.k*y+c.k*z
 return {I(x),I(y),I(z),I(nx),I(ny),I(nz),I(r),I(g),I(b),I(a),I(u),I(v)};
#undef I
}
uint8_t encode_component(float v){return static_cast<uint8_t>(clamp(roundf(v*255),0.f,255.f));}
template <class A> bool read_exact(A* dst,int n=1){return fread(dst,sizeof(A),n,stdin)==static_cast<size_t>(n);}
int main(){
#ifdef _WIN32
 _setmode(_fileno(stdin), _O_BINARY);
 _setmode(_fileno(stdout), _O_BINARY);
#endif
 vector<Pixel> tex0(1024*1024),tex1(1024*1024);
 int count;
 if(!read_exact(tex0.data(),tex0.size())||!read_exact(tex1.data(),tex1.size())||!read_exact(&count))return 1;
 for(int item=0;item<count;++item){
  int family,nw,nl;
  float center,span;
  if(!read_exact(&family)||!read_exact(&nw)||!read_exact(&nl)||
     !read_exact(&center)||!read_exact(&span))return 2;
  if(nw<3||nl<3||nw%3||nl%3||nw>200000||nl>200000||span<=0)return 3;
  vector<Vertex> geometry(nw+nl);
  if(!read_exact(geometry.data(),geometry.size()))return 4;
  auto& tex=family==0?tex0:tex1;
  vector<Point> pos(geometry.size());
  vector<Result> canvas(grid*grid);
  vector<Pixel> film(size_px*size_px);
  for(int view=0;view<17;++view){
   const float azimuth=2*pi*(view%8)/8, vertical=view==16?pi*.5f:view<8?0:pi*.25f;
   const float ca=cosf(azimuth),sa=sinf(azimuth),ce=cosf(vertical),se=sinf(vertical);
   const float k=grid/span;
   fill(canvas.begin(),canvas.end(),Result{0.f,0.f,0.f,-1000.f});
   for(int i=0;i<nw+nl;++i){
    auto &p=geometry[i];
    float lateral=ca*p.x-sa*p.z, deep=sa*p.x+ca*p.z, up=p.y-center;
    pos[i]={lateral*k+.5f*grid-.5f,(se*deep-ce*up)*k+.5f*grid-.5f,deep*ce+se*up};
   }
   for(int pass=0;pass!=2;++pass){
    bool leaf=pass==1;
    for(int j=leaf?nw:0;j<(leaf?nw+nl:nw);j+=3){
     Point a=pos[j],b=pos[j+1],c=pos[j+2];
     int x0=max(0,int(ceilf(min({a.x,b.x,c.x}))));
     int x1=min(grid-1,int(floorf(max({a.x,b.x,c.x}))));
     int y0=max(0,int(ceilf(min({a.y,b.y,c.y}))));
     int y1=min(grid-1,int(floorf(max({a.y,b.y,c.y}))));
     float det=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
     if(fabsf(det)<1.e-9f)continue;
     float xb=(c.y-a.y)/det,yb=(a.x-c.x)/det,xc=(a.y-b.y)/det,yc=(b.x-a.x)/det;
     for(int y=y0;y<=y1;++y)for(int x=x0;x<=x1;++x){
      float wb=xb*(x-a.x)+yb*(y-a.y),wc=xc*(x-a.x)+yc*(y-a.y),wa=1.f-wb-wc;
      if(wa<-.0001f||wb<-.0001f||wc<-.0001f)continue;
      auto &pixel=canvas[y*grid+x];
      float depth=wa*a.z+wb*b.z+wc*c.z;
      if(depth<=pixel.depth)continue;
      const auto p=blend(geometry[j],geometry[j+1],geometry[j+2],wa,wb,wc);
      if(leaf){
       Pixel t=tex[clamp(int(p.v*1024),0,1023)*1024+clamp(int(p.u*1024),0,1023)];
       if(t.a<100)continue;
       float blade=t.r/255.f, pigment=t.g/255.f;
       float hue=.67f*blade+.13f*pigment+.18f*p.b+.076f;
       float value=clamp(p.r*(.62f+.52f*blade)*(.83f+.34f*p.b),.18f,1.28f);
       float variation=clamp(.34f+.485f*value,.37f,.985f);
       if(t.b<23){hue=.172f;variation=.096f;}
       pixel={hue,variation,.5f+.44f*p.ny,depth};
      }else{
       const bool white=(family==0||family==1||family==3)&&p.y<1.13f;
       pixel={white?.946f:clamp(.441f-p.y*.041f,.137f,.438f),.066f,.5f+.45f*p.ny,depth};
      }
     }
    }
    for(int y=0;y<size_px;++y)for(int x=0;x<size_px;++x){
     Result sum{0,0,0,0};
     int n=0;
     for(int v=0;v<supersample;++v)for(int u=0;u<supersample;++u){
      const auto &p=canvas[(y*supersample+v)*grid+x*supersample+u];
      if(p.depth<-100)continue;
      ++n;sum.r+=p.r;sum.g+=p.g;sum.b+=p.b;
     }
     float w=1.f/max(n,1);
     film[y*size_px+x]={encode_component(sum.r*w),encode_component(sum.g*w),encode_component(sum.b*w),encode_component(n/float(supersample*supersample))};
    }
    if(fwrite(film.data(),sizeof(Pixel),film.size(),stdout)!=film.size())return 5;
   }
  }
 }
 return 0;
}
