"""Authored routines in game coordinates. No records of real people.
Routes and their control vertices are editable in metres. Run --walk-audit
in the game after editing to check static geometry and all event layouts.
"""
from pathlib import Path
from math import sin,cos,pi
import json
OUT=Path(__file__).resolve().parents[1]/'game/data'
routes={}
cast=[]
def line(name,*pairs,loop=False):
    assert name not in routes
    routes[name]={'vertices':[[round(a,3),round(b,3)] for a,b in pairs],'loop':loop}
    return name
def post(key,x,z):
    return line(key,(x,z))
def walker(key,name,dress,path,u,pace,role,words,*,yaw=0,colors=None,night=True,act='',event='',extra=None):
    item={'id':key,'name':name,'style':dress,'route':path,'offset':u,'speed':pace,
          'yaw':yaw,'role':role,'lines':words.split('|'),'night':night}
    if act:item['action']=act
    if colors:item['colors']=colors
    if event:item['event']=event
    if extra:item['special']=extra
    cast.append(item)
# Xuezi Road. Keep the two stalls and the arch between the two walking lines.
line('avenue_west',(-309.18,-360.),(-309.92,-312),(-311.23,-237),(-311.85,-183),(-312.64,-117))
line('avenue_center',(-302.68,-361.4),(-303.39,-323),(-304.22,-281),(-305.75,-203),(-307.71,-104))
line('avenue_east',(-299.5,-310),(-300.45,-271),(-301.3,-226),(-303.31,-135))
line('avenue_south',(-310.06,-74),(-310.79,-25),(-311.25,32))
walker('song_zhi','宋知','reading','avenue_west',.234,1.39,'学生','等我把这道题做完再去吃饭。|我带了两把伞，可每次下雨都忘在宿舍。')
walker('gu_yan','顾言','everyday','avenue_west',.514,1.59,'学生','这棵树的影子再挪一点，长椅上就凉快了。|你刚才有没有看见一只橘猫？',colors={'jacket':2,'accent':0})
walker('lin_yu','林予','casual','avenue_west',.86,1.18,'学生','我在找一件落在长椅上的外套。|如果看见了，帮我把它挂在椅背上吧。',night=False)
walker('zhao_ming','赵明','welcome','avenue_center',.225,-1.3,'学生会','这条步道够宽，我们把摊位分成了两排。|我在等社团的同学来取折叠桌。',extra={'market':'你过来得正好。往彩门那边走，第一排还有盖章的地方。'})
walker('mei_an','梅安','neo','avenue_center',.06,-1.46,'摄影社','拍树影要快，风一吹就全变了。|我刚刚拍到一只猫在追自己的尾巴。')
walker('jing_yue','景悦','nova','avenue_center',.389,-1.27,'动漫社','我的发夹掉了一颗星星。你看得出来吗？|没关系，包里还有一颗备用的。',night=False)
walker('wang_ting','汪庭','strings','avenue_center',.692,-1.4,'音乐社','今晚彩排，刚想起来拨片还在桌子上。|多走两步也好，今天风很舒服。')
walker('ye_song','叶颂','street','avenue_east',.071,1.23,'学生','旧书摊淘到的那本画册，还夹着一张电影票。|我正准备照着画册里的角度拍一张。',night=False)
walker('ning_yu','宁语','linen','avenue_east',.76,1.54,'志愿者','我们今天给树池边上的花浇水。|新叶子长得真快。',colors={'jacket':5,'bottom':3})
walker('fei_fei','霏霏','casual','avenue_south',.56,1.46,'学生','沿着树荫走吧，能少晒一会儿。|下次我想骑车来。',colors={'bottom':9,'jacket':4})
walker('tian_an','田安','union',post('books',-306.84,-301.78),0,0,'学生会','找到你要的书了吗？我这儿有旧书摊的名单。|上次交换旧书，有人拿走了一整套科幻小说。',yaw=2.82,extra={'winter':'侧面风太大，得给那摞书压个镇纸。'})
walker('xu_miao','徐苗','contrast',post('outfits',-305.75,-302.57),0,0,'服装社','这条裙子是我自己改的，走快点就能看见裙摆的褶子。|衣服喜欢就穿。你要不要也试试？',yaw=1.49,night=False)
# Northern plazas, lobby to courtyard, two sheltered walks.
line('canteen',(-312.54,-382.89),(-303.3,-382.96),(-296.2,-382.73),(-289.39,-382.61))
line('library',(-306.81,-705.45),(-300.9,-705.18),(-296.42,-705.83),(-292.4,-710.53),(-287.51,-713.65),(-282.89,-713.4))
line('n_passage',(-338.98,-600.1),(-339.29,-595.48),(-339.24,-589.23),(-338.99,-585.02))
line('student_plaza',(-303.13,-590.48),(-285.4,-590.61),(-267.5,-589.62))
# Keep the return walk on the courtyard side of both manual doors.
line('six',(-205.21,-311.36),(-207.56,-303.44),(-211.41,-301.93),(-218.57,-304.10))
line('seven',(-343.67,-174.12),(-338.65,-163.85),(-335.48,-157.45))
line('service',(-306.26,-85.29),(-272.9,-84.82),(-246.15,-84.32),(-212.3,-83.54))
walker('xia_wen','夏问','everyday','canteen',.26,1.28,'学生','我室友只说帮忙带饭，没说想吃什么。|再猜错一次，我就让他自己下楼。',colors={'jacket':6,'pack':4})
walker('lan_zhou','蓝舟','exams','library',.59,1.32,'读书会','我来还一本借了两次都没看完的书。|下一本挑薄一点的。')
walker('gao_yun','高云','reading','n_passage',.18,-1.51,'实验室助理','从东门进去就是二楼，风小一些。|我先去还实验室钥匙了。',colors={'jacket':3})
walker('chen_qi','陈七','band','student_plaza',.34,1.19,'音乐社','今天的排练提前了。我得去搬那两只音箱。|你想看演出的话，我给你留个位子。')
walker('ming_fei','明霏','dance',post('dance_a',-282.42,-585.65),0,0,'舞蹈社','我们在磨最后那个转身。要一起跳吗？|站在我旁边，先跟着数八拍。',yaw=1.32,act='dance')
walker('zhu_xu','祝栩','locking',post('dance_b',-281.83,-583.37),0,0,'舞蹈社','到第四拍，肩膀松下来。|你试试，动作小一点更容易跟上。',yaw=1.33,act='dance')
walker('yue_mo','岳墨','neo','six',.46,-1.14,'学生','我把车停在院子里了。|穿过中厅那两道玻璃门，走几步就到。',colors={'dye':0,'jacket':4})
walker('xu_lin','许琳','linen','seven',.31,1.27,'学生','在楼下等我室友，她说再过五分钟。|这是她第三个五分钟了。',colors={'jacket':3,'pack':5})
walker('yu_ting','于汀','exams','service',.49,1.58,'学生','穿过这里，去那边的小广场。|我在赶一份刚打印的报告。',colors={'jacket':9,'bottom':8})
# Central axis, Moon Plaza, east/south approaches.
line('causeway',(.49,137.8),(.72,166.8),(.81,198.4),(.86,223.4))
line('causeway_east',(5.35,138.),(5.62,183.),(5.53,224.))
line('stone',(-4.58,239.),(-4.66,269.31),(-4.62,278.25))
line('steps',(-6.23,91.2),(-5.87,84.),(-5.36,76.2),(-5.08,64.),(-5.21,52.06))
line('main',(-19.3,41.24),(-7.67,41.13),(11.,40.84),(27.7,40.51))
line('museum',(10.39,-132.),(6.41,-131.94),(1.8,-131.86))
line('institute',(156.8,290.),(156.63,306.02),(156.88,306.9))
line('main_road',(-12.6,376.),(-12.63,359.),(-12.71,321.))
walker('huang_lu','黄麓','casual','causeway',.58,-1.21,'学生','湖边比我想的凉，我得把外套找出来。|你也在等日落吗？',extra={'winter':'看，栏杆背风的一面还积着雪。'})
walker('bai_su','白溯','run','causeway_east',.13,2.83,'跑团','再跑到那棵松树，我就休息一下。|一起跑吗？我可以放慢一点。',night=False,colors={'jacket':6})
walker('qu_wan','曲晚','union','stone',.42,-1.4,'学生会','约好在石头边见，我还是来得太早。|下次约个更好找的位置吧。',colors={'jacket':0,'bottom':3})
walker('lian_bo','连波','street','steps',.18,1.22,'摄影社','从下面往回看，能把台阶的弧线拍全。|等云散了再拍一张。',night=False,colors={'jacket':3})
walker('xiao_zhi','肖芷','welcome','main',.68,-1.41,'学生会','合照还差一个人。你看见背吉他包的同学了吗？|没关系，我们再等一会儿。')
walker('wu_liu','吴柳','linen','museum',.47,-1.13,'讲解员','我把讲解词写在小卡上，结果全记住了。|最紧张的是开头那两句。',night=False,colors={'jacket':1,'bottom':9,'dye':0})
walker('pan_gu','潘谷','everyday','institute',.43,1.53,'学生','这次总算没忘记带电脑的电源。|不过，我好像把门卡忘了。',night=False,colors={'jacket':10,'pack':3})
walker('he_ping','何平','reading','main_road',.58,-1.5,'学生','往前走，我跟你顺一段路。|今天想早点到教室，坐靠窗的那排。',colors={'jacket':1,'pack':2})
walker('shu_ying','舒影','nova',post('lake_photo',-1.33,103.56),0,0,'动漫社','等水静下来，我想拍一张倒影。|起风的时候也很好看，就是难对焦。',yaw=-1.7,colors={'jacket':9,'dye':7},extra={'winter':'今天换了件厚衣服。头上的雪能不能帮我拍掉？','concert':'舞台灯一亮，水里的颜色也跟着变了。'})
# Athletics, teaching and hillside.
for j,lane in enumerate([1,4,6,2,3,5]):
    radius=36.5+(lane-.5)*1.22
    vertices=[]
    for s in [1,-1]:
        for i in range(23):
            angle=(i/22.-1.)*pi
            vertices.append((-261.+s*radius*cos(angle),161.+s*(radius*sin(angle)-42.)))
    line('lane%d'%lane,*vertices,loop=True)
    if j>2:
        walker(['wang_lin','chen_kai','ran_xu'][j-3],['王霖','陈凯','冉旭'][j-3],
               ['dance','everyday','linen'][j-3],'lane%d'%lane,
               .955,[-3.25,-3.42,-3.11][j-3],'跑团','跑完一圈再聊吧。|先让我调整一下呼吸。',
               colors={'jacket':[1,6,8][j-3],'bottom':9,'accent':0},event='sports')
        continue
    walker(['an_yan','gao_hong','zeng_jun'][j],['安言','高泓','曾珺'][j],['run','locking','run'][j],'lane%d'%lane,
        [.854,.962,.785][j],[-3.11,-2.92,-3.48][j],'跑团',
        ['帮我数着点，我又忘了这是第几圈了。|慢一点也行，跑完这圈一起拉伸。','先让我喘口气。|我答应朋友今天不偷偷抄近路。','冲过终点那条线，就能去喝水了。|今天顺风，跑得还挺轻松。'][j],
        colors={'jacket':[7,6,3][j],'accent':[0,1,2][j]},night=j==0,
        extra={'sports':'下一组要检录了，帮我看一眼号码牌。'})
line('teaching',(-259.86,46.85),(-235.91,46.68),(-219.48,46.59))
line('eastclass',(-172.2,46.3),(-147.81,46.21))
line('thirteen',(147.21,-395.91),(155.09,-393.09),(179.68,-384.3),(191.97,-379.91))
line('fourteen',(151.54,-469.45),(146.59,-487.61),(142.45,-513.04),(140.83,-527.67),(137.94,-538.27),(129.13,-578.1),(118.06,-617.64))
line('garden',(-126.8,-475.04),(-126.43,-466.5),(-126.62,-461.26))
line('apron',(-406.21,-510.06),(-402.1,-510.74),(-398.74,-510.37))
walker('shen_mu','沈木','street','teaching',.21,1.26,'车队','我正要去车队，手上全是机油。|这件外套还好，脏一点看不出来。',colors={'jacket':10,'dye':2},night=False)
walker('tang_tang','唐棠','reading','eastclass',.44,-1.34,'学生','我想在上课前再看一眼昨天的笔记。|幸好昨天把页码写在手上了。',colors={'jacket':6,'pack':0},night=False)
walker('jiang_he','江荷','casual','thirteen',.52,1.36,'学生','爬完这段坡，我得坐会儿。|刚才还说要跑上来呢。',colors={'jacket':3,'bottom':1})
walker('ma_fan','马帆','everyday','fourteen',.51,-1.18,'学生','上楼才想起来，快递还没拿。|不如明天再跑一趟吧。',colors={'jacket':4,'accent':1,'pack':0})
walker('su_yue','苏越','strings','garden',.49,1.23,'音乐社','今天就坐在亭子旁边练一会儿吧。|吉他包太沉了，背一路肩膀都酸了。',night=False,colors={'jacket':1})
walker('chen_fei','陈菲','exams','apron',.73,1.04,'学生','别吓着它们，隔远一点也能看清。|你看，后面那一只快追上来了。',night=False,extra={'winter':'天鹅上了冰面，走起来一摇一摆的。'})
# The event layers never put a pedestrian on the stage or in the vehicle lane.
for key,name,look,x,z,yaw,line1 in [
 ('market_pair','时雨','welcome',-302.19,-333.4,1.531,'社团摊位在两边，中间得留一条路给大家走。'),
 ('market_ink','杨扬','street',-304.21,-345.8,-1.548,'印章放在这边，要不要盖一个？'),
 ('concert_band','余乐','band',6.85,105.6,3.1,'下一首是我们排了一个月的曲子。'),
 ('concert_friend','谢雨','dance',10.07,109.47,3.07,'我们在等前奏。站我旁边就能看见。'),
 ('sports_crew','谢时','welcome',-288.34,197.2,1.32,'跑完的同学来这边拿水。'),
 ('sports_guest','游云','linen',-284.98,197.55,1.74,'我来给室友加油，嗓子都快哑了。')]:
    walker(key,name,look,post(key,x,z),0,0,'活动现场',line1,yaw=yaw,event=key.split('_')[0],act='dance' if key=='concert_friend' else '')
# Neighbourhood roles are separate from temporarily assigned crews.
# The first set stands behind the market counters in the 2026 recruitment
# footage. No personal identity or recognisable likeness from the video.
stewards=[
 ('向晴','linen','明信片翻到背面，还有一行字。'),
 ('岳平','everyday','想试一下纸飞机吗？折痕压平就好。'),
 ('季星','nova','我们的社刊今天刚印好，要翻翻看吗？'),
 ('毛羽','reading','我在拼一架小卫星模型，只差这两块。'),
 ('江时','welcome','签到表放在这里，洗手间在另一边。'),
 ('白榆','street','这批照片刚洗出来。我最喜欢第二张。'),
 ('安妮','dance','我们今晚在广场排舞。想来的话也可以跟着跳。'),
 ('傅琛','union','还有两卷胶带。隔壁缺的那卷我来送。'),
 ('于帆','casual','旧衣改造摊位在这儿，别把扣子扔了。'),
 ('成辰','exams','解完题就可以领一张小贴纸。'),
 ('卓然','locking','这儿是舞社，我们在等下一位表演者。'),
 ('周南','contrast','这些发卡都是昨天晚上做的。'),
 ('柏原','neo','我们把旧键帽做成了挂坠。'),
 ('路宁','strings','记得自己的第一次登台吗？我当时差点忘了和弦。'),
 ('言希','street','这是天文社的星图，拿回去贴在墙上吧。'),
 ('乔河','everyday','右边那张纸裁得窄一点，机翼就能展开了。'),
 ('乔青','union','等大家散了，记得把桌子收起来。'),
 ('南枝','linen','这个摊位可以写一封给明年自己的信。'),
 ('蔡新','reading','那道几何题的另一个解法写在背面。'),
 ('陶零','casual','我们在给模型的着陆架上颜色。')]
for j,(name,style,words) in enumerate(stewards):
    side=2*(j%2)-1
    z=-356.65+(j//2)*3.63
    x=-302.65+(z+363.85)*(-.01944)+side*3.54
    key='booth_%02d'%j
    walker(key,name,style,post(key,x,z+.17*((j%3)-1)),0,0,'市集摊主',words,yaw=side*pi*.5+.061*(1-j%3),
           colors={'jacket':[6,0,4,7,2,10,9,0,4,1,2,9,10,0,8,6,5,0,11,3][j],'bottom':[3,1,7,8,9][j%5]},event='market')
for j,(x,z) in enumerate([(-304.39,-354.51),(-301.55,-349.24),(-304.16,-340.64),
                           (-302.06,-337.39),(-304.53,-331.55),(-307.16,-319.3),(-299.78,-318.7)]):
    key='visitor_%02d'%j
    walker(key,['言昭','潘溪','高青','江明','张溪','王齐','蒋非'][j],
           ['everyday','welcome','exams','street','contrast','nova','casual'][j],
           post(key,x,z),0,0,'市集访客',
           ['我已经集了七枚章，最后一枚在哪个摊位？','再往前走走。那边好像在拼模型。','这是我第一次参加社团市集。','这张贴纸我还没有。','他们今天也来了，我得去打个招呼。','拍照时能不能帮我拿一下包？','还以为会下雨，今天天气倒是不错。'][j],
           yaw=[1.267,-1.491,1.64,-1.53,1.73,2.21,2.95][j],colors={'jacket':[5,8,4,1,0,3,7][j]},event='market')
# Six stage marks in the graduation footage. The actual people are fictional.
for j,x in enumerate([-4.65,-2.81,-.941,.941,2.81,4.65]):
    key='show_%02d'%j
    walker(key,['孙朗','柯冉','罗澜','田雨','伍非','徐亦'][j],
           ['union','linen','contrast','nova','locking','band'][j],
           post(key,5.32+x,120.69+.067*cos(j*1.207)),0,0,'毕业演出',
           ['等灯光亮起来就轮到我们了。','我们准备了一首新歌。','这首歌写给一起上过课的朋友们。','刚才在台下看到室友了！','这个舞台比排练室宽多了。','唱完这首，我们一起去合影吧。'][j],
           colors={'jacket':[11,0,2,7,10,5][j],'bottom':[9,0,3,1,8,9][j]},event='concert',act='perform')
# Officials and spectators stay on the grass apron clear of all eight lanes.
for j,z in enumerate([121.9,128.55,132.71,137.57,151.04,152.84,158.85,166.23,184.43,187.7,191.28,194.58]):
    key='trackside_%02d'%j
    walker(key,['徐时','宁希','夏然','李新','陈曦','林河','谷溪','林子','汤琪','郭予','沈帆','乐亦'][j],
        ['casual','everyday','reading','exams','street','welcome','union','locking','everyday','union','welcome','linen'][j],
        post(key,-296.816+.112*cos(j*1.9),z),0,0,'场边同学',
        ['别踩进跑道，下一组就快到了。','小组第一！我得马上告诉队长。','再加把劲！','这里拍照正好能拍到弯道。','你听，大家都在喊他的名字。','等他们跑过去我们再走。'][j%6],
        yaw=1.1+.27*sin(j*2.1),colors={'jacket':[6,0,1,9,4,2,6][j%7]},event='sports')


def build():
    library=json.loads((OUT/'wardrobe.json').read_text())
    styles={v['id'] for v in library['outfits']}
    assert len({v['id'] for v in cast})==len(cast) and len({v['name'] for v in cast})==len(cast)
    for who in cast:
        assert who['style'] in styles and who['route'] in routes
        for k,v in who.get('colors',{}).items():assert k in library['palettes'] and v in range(len(library['palettes'][k]))
        assert (len(routes[who['route']]['vertices'])==1)==(who['speed']==0)
    assert set(routes)=={r['route'] for r in cast}
    assert styles=={r['style'] for r in cast}
    for who in cast:
        if who['route'].startswith('lane'):
            who['lane']=int(who['route'][4:])
    meta=dict(version=1,fictional=True,paths=routes,people=cast)
    (OUT/'residents.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1)+'\n')
    print('Paths',len(routes),'cast',len(cast),'regular',sum('event' not in r for r in cast),'only during event',sum('event' in r for r in cast))
if __name__=='__main__':build()
