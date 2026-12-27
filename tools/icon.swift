import AppKit
import Foundation
let base=CommandLine.arguments[1]
for size in [16,32,128,256,512] {
 for scale in [1,2] {
 let side=CGFloat(size*scale)
 let img=NSImage(size:NSSize(width:side,height:side))
 img.lockFocus()
 let ctx=NSGraphicsContext.current!.cgContext
 ctx.scaleBy(x:side/1024,y:side/1024)
 func color(_ r:Int,_ g:Int,_ b:Int)->NSColor {NSColor(srgbRed:CGFloat(r)/255,green:CGFloat(g)/255,blue:CGFloat(b)/255,alpha:1)}
 let frame=NSBezierPath(roundedRect:CGRect(x:52,y:52,width:920,height:920),xRadius:212,yRadius:212)
 frame.addClip()
 NSGradient(starting:color(15,51,69),ending:color(28,113,119))!.draw(in:frame,angle:80)
 color(248,166,95).setFill()
 NSBezierPath(ovalIn:NSRect(x:299,y:365,width:426,height:426)).fill()
 func r(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat){NSBezierPath(rect:NSRect(x:x,y:y,width:w,height:h)).fill()}
 color(255,244,215).setFill()
 r(155,312,714,142);r(310,443,404,90);r(415,530,194,118);r(465,646,94,86);r(502,730,20,125)
 r(145,450,734,15);r(288,529,448,17);r(397,642,230,16);r(453,722,118,12);r(125,300,774,17)
 color(21,66,74).setFill()
 for x in 0...12{r(187+CGFloat(x)*52,313,26,97)}
 for x in 0...2{r(447+CGFloat(x)*52,547,26,67)}
 color(127,212,200).setFill()
 r(211,245,602,12);r(320,190,384,10)
 img.unlockFocus()
 let name="icon_\(size)x\(size)"+(scale==2 ? "@2x" : "")+".png"
 let bitmap=NSBitmapImageRep(data:img.tiffRepresentation!)!
 try bitmap.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:base+"/"+name))
 }
}
