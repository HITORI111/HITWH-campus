"""Generate a tiny relative-path manifest for optional, project-local photo
inspection. It contains no photographs. Keep the archive out of .app builds.
"""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'game/data'

def make():
    if not (ROOT/'references/catalog.json').exists():
        return json.loads((ROOT/'sources/guide.json').read_text())
    tour=json.loads((DATA/'world.json').read_text())['tour']
    catalog=json.loads((ROOT/'references/catalog.json').read_text())
    files={q['path']:q for q in catalog['items']}
    aerial={int(p.split('/')[-1].split('.')[0]):p for p in files if p.startswith('hitwh-aerial/photos/')}
    cards={}
    def assign(ids,file,style="inset",caption="",crop=None):
        if isinstance(file,int):file=aerial[file]
        elif file not in files:file='campus-fieldwork/'+file
        rec=files[file]
        assert (ROOT/'references'/file).exists()
        for k in ids.split():
            assert k in {q['id'] for q in tour} and k not in cards,k
            cards[k]=dict(file=file,label=caption or rec['id'],mode=style)
            if crop:cards[k]['crop']=crop
    for v in tour:
        if 'reference' in v:
            assign(v['id'],v['reference'],'width' if 'height' in v else 'inset')
    assign('h_link','parallel/views/13.jpg',caption='模型图版 13 · 主楼北坡')
    assign('h_bank','358853967/047p9.jpg',caption='实拍 00:47.90 · 后翼山花和高处入口',crop=[542,301,376,354])
    assign('h_tunnel','parallel/views/under.png',caption='模型视频 22.95 秒 · 桥下')
    # Original façade crops only. The right-hand proposed additions were
    # never installed on these buildings. A plan is not a door photograph.
    for key,no,crop in [
        ('dorm174336461_0',4,[1514,1220,581,536]),
        ('dorm155225090_0',5,[1512,1782,578,714]),
        ('dorm174336462_0',6,[1516,2521,573,920]),
        ('dorm425467441_0',8,[2702,2884,577,437]),
        ('dorm424022301_0',10,[3897,2866,571,461]),
        ('dorm425467438_0',11,[5092,1159,578,438]),
        ('dorm657768306_0',12,[5092,2869,578,448])]:
        assign(key,'survey/dorm-lifts.jpg',caption=f'{no} 公寓 · 公示左侧原状照，位置标线是拟建方案',crop=crop)
    assign('six_tunnel six_court','survey/dorm-repair.jpg',caption='六公寓总图 · 玻璃门和中厅依据现场补充',crop=[790,2880,505,448])
    assign('dorm155225091_0 dorm174336463_0 dorm174336460_0','survey/dorm-repair.jpg',caption='一至三公寓 · 仅对照楼翼与入口台阶',crop=[561,3255,472,363])
    assign('eight_bay','survey/dorm-lifts.jpg',caption='八公寓原状 · 端部窗列及阳台',crop=[2698,3745,577,439])
    assign('service_through','survey/dorm-repair.jpg',caption='大学生服务区 · 仅对照门坪和院落',crop=[472,3448,418,321])
    assign('xueyuan','parallel/views/27.jpg',caption='模型图版 27 · 学苑餐厅与两侧外梯，非实拍')
    assign('road14','dorm14.png','height','十四公寓 · 路口实拍')
    assign('home7 seven_link seven_stairs dorm636443696_0','survey/dorm-repair.jpg',caption='七公寓 · 2025 修缮总平面',crop=[274,3130,497,354])
    assign('dorm1301_0 dorm1302_0 hill_green','survey/13-asbuilt.jpg',caption='十三公寓 · 2024 竣工图',crop=[3102,1562,805,825])
    assign('dorm1401_0 dorm1402_0 dorm1403_0 step14 step14b step14c step14s','survey/14-review.jpg',caption='十四公寓 · 竣工核实批前图',crop=[3380,744,1380,2720])
    assign('tennis_e','39456868193/012.jpg')
    assign('tennis_w','358853967/218-50.jpg',caption='操场西侧 · 2021 航拍 03:38.5')
    assign('library stone library_bikes',29)
    assign('lib_flights','snow/44.webp')
    assign('canteen door_nine dorm425467442_0 fly_food','358853967/259p533.jpg')
    assign('xuezi_check promenade','358853967/252.jpg')
    assign('meet ginger','39456868193/026.jpg',caption='招生片 · 步行街摊位')
    assign('n_front','358853967/233p9.jpg')
    assign('n_entry',32)
    assign('plaza','358853967/232p4.jpg')
    assign('coffee','358853967/230p9.jpg')
    assign('dance',28)
    assign('fly_court',27)
    assign('tanhai storage',33)
    assign('museum fly_history',15)
    assign('arcade museum_porch','814528380/081.jpg')
    assign('museum_yard','snow-mov/10.jpg')
    assign('lake_walk steps fly_steps fly_axis sun moon bath_sun bath_moon',11)
    assign('crabapple',26)
    assign('lilac',23)
    assign('pond',22)
    assign('swan watch_swans',25)
    assign('red_walk',24)
    assign('south_gate south_top',7)
    assign('motto_low motto_step',10)
    assign('south_road','358853967/239-50.jpg')
    assign('main_name','snow-mov/05.jpg')
    assign('h_court',13)
    assign('study_west','358853967/yanxue-338p5.jpg')
    assign('north_port','358853967/yanxue-230.jpg')
    assign('study_top',8)
    assign('h_recess',3)
    assign('res_south','358853967/343p8.jpg')
    assign('res_side','358853967/349p82.jpg',caption='航拍夜景 · 右侧拱廊，非正门实拍')
    assign('res_dome','358853967/yanxue-230.jpg')
    assign('stadium_west stadium_sprint track_team','39456868193/029.jpg')
    assign('homes track_plaza','358853967/liuyuan-217p25.jpg')
    assign('g_teaching','358853967/g-225p52.jpg')
    assign('m_teaching','358853967/m-222p38.jpg')
    assign('mg_top',9)
    assign('east_yard','parallel/views/17.jpg',caption='模型图版 17 · 院口朝内')
    assign('east_core east_above','39456868193/001.jpg',caption='招生片 00:01 · 东院双梯间',crop=[1280,482,466,269])
    assign('a_wing a_roof','814528380/025p13.jpg',caption='航拍 00:25.13 · A 楼与附房',crop=[1230,585,660,346])
    assign('east_row east_bend','39456868193/001.jpg',caption='招生片 00:01 · 槐云路北面',crop=[1217,617,498,331])
    assign('east_backlot',3)
    assign('ce_yard e_entry labs_top','358853967/056p4.jpg',caption='航拍 00:56.4 · C、E、F 楼',crop=[0,300,622,313])
    assign('c_entry','358853967/142p86.jpg',caption='航拍 02:22.86 · C 楼南侧',crop=[1432,459,486,478])
    assign('tank_lab',3)
    assign('goddess',19)
    assign('muhly fly_muhly fly_flowers',18)
    assign('harp fly_park',20)
    assign('dial',17)
    assign('fly_training car','39456868193/025-49.jpg')
    assign('fly_north',4)
    # Keep separate images in order of the guide, including the road-level
    # 14 photograph. Do not call a different viewpoint a matched comparison.
    links={o['id']:cards[o['id']]for o in tour if o['id'] in cards}
    return links

def build():
    links=make()
    (DATA/'evidence.json').write_text(json.dumps(links,ensure_ascii=False,indent=1)+'\n')
    print('Guide references',len(links),'approximate poses',sum(v['mode']!='inset'for v in links.values()),
          'individual files',len({v['file']for v in links.values()}))
if __name__=='__main__':build()
