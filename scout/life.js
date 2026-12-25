const KEY='hbp.wing.school.v2'
const schedule=[
 ['meal','07:30','大礼堂','在长桌旁吃早餐','hall'],
 ['brew','09:00','魔药教室','调出一瓶雾露','pot'],
 ['page','12:30','有求必应屋','找回失落的星图','vault'],
 ['charm','14:00','咒语练习室','点亮星轮','magic'],
 ['field','16:00','魁地奇球场','从草坪辨认球门','grass'],
 ['star','19:00','天文塔','校准浑天仪','upper'],
 ['write','20:30','壁炉休息室','整理一天的观察','desk'],
 ['sleep','22:00','宿舍','回床边休息','dorm']
]
const times=['晨光','午后','黄昏','入夜']
const inks=['烟蓝','琥珀','苔绿']
export function life({$,jump,effect,toast,west}){
 const empty=()=>({day:1,period:0,notes:{},visits:[],archive:[],ink:0,glow:false,steps:0,practice:false,west:false})
 const state=empty()
 try{const old=JSON.parse(localStorage.getItem(KEY));if(old&&old.day&&old.notes)Object.assign(state,old)}catch{}
 let action,canSave=true
 function save(){
   try{localStorage.setItem(KEY,JSON.stringify(state))}catch{canSave=false}
   $('daylight').textContent=times[state.period]+'  ↻'
 }
 function close(){if($('paper').open)$('paper').close()}
 function page(title,body,menu=[]){
   $('date').textContent='第 '+state.day+' 天    ·    '+times[state.period]
   $('headline').textContent=title;$('story').textContent=body;$('papermenu').replaceChildren()
   for(const [label,handler] of menu){
     const b=document.createElement('button');b.textContent=label
     b.onclick=()=>{close();handler()}
     $('papermenu').append(b)
   }
   if(!$('paper').open)$('paper').showModal()
 }
 $('shut').onclick=close
 function note(id,line,period){
   state.notes[id]=line
   if(period!=null)state.period=Math.max(period,state.period)
   save();effect();toast(line)
 }
 function journal(){
    const count=Object.keys(state.notes).length
    page('今日课表', (count?'今天留下了 '+count+' 条笔记。':'从宿舍向南，穿过壁炉间。出门右转下两段石阶，走南门去吃早饭。')+'\n也可以按自己的顺序探索。点课表可直接前往。'+(!canSave?'\n此浏览器仅在当前页面保留进度。':''),
       [...schedule.map(([id,time,room,label,key])=>[(state.notes[id]?'✓  ':'○  ')+time+'　'+room+' · '+label,()=>jump(key)]),
        ['翻看手记和往日记录',diary]])
 }
 function diary(){
    const entries=Object.values(state.notes).map(n=>'· '+n)
    page('我的手记',(entries.length?entries.join('\n'):'今天的羊皮纸还是空的。')+(state.archive.length?'\n\n'+state.archive.slice(-6).reverse().join('\n'):'')+'\n\n'+(canSave?'笔记保存在本机浏览器。':'本次笔记仅在本页有效。'),[['回到课表',journal]])
 }
 function sleep(){
   page('帷幔后的床铺','床头的小灯还亮着。睡下会把今天的笔记收入手记，明天会换一张魔药课配方。',[['熄灯，睡到次日清晨',()=>{
     const log=['第 '+state.day+' 天　'+(Object.values(state.notes).join(' ')||'在城堡里漫步。')]
     const archive=[...state.archive,...log].slice(-12)
     const day=state.day+1
     Object.assign(state,empty(),{archive,day})
     save();jump('dorm');toast('第 '+day+' 天，晨光透进了宿舍。')
   }],['在床头读手记',diary]])
 }
 function eat(){
   page('长桌上的早餐','烤面包还热着。桌边压着一张课表，第一节魔药课在楼梯厅东侧。',[
    ['取一份热粥和蜂蜜面包',()=>note('meal','早饭是热粥和蜂蜜面包。')],
    ['倒一杯南瓜汁，拿走烤面包',()=>note('meal','带了一片面包去上课。')],
    ['看课表',journal]])
 }
 const formulas=[['月露','星砂','逆时针搅拌'],['星砂','月露','顺时针搅拌'],['月露','月露','顺时针搅拌']]
 function potion(){
   let seq=formulas[(state.day-1)%3],n=state.steps
   if(n===3)return page('一瓶雾露','蓝绿色的液面映出穹顶。配方已经记进手记。',[['清空坩埚再练一次',()=>{state.steps=0;save();effect();potion()}],['查看手记',diary]])
   page('魔药课 · 雾露','翻开桌上的配方\n'+seq.join('   →   ')+'\n\n'+['坩埚里是澄清的底液。','坩埚边沿泛起一层紫色。','液面泛金，到了搅拌的时候。'][n],(n<2?['月露','星砂']:['顺时针搅拌','逆时针搅拌']).map(i=>[i,()=>{
       if(i!==seq[n]){state.steps=0;save();effect();toast('药液结成了硬壳，已换回底液。按 F 重试。');return}
       state.steps++
       if(state.steps===3)note('brew','雾露已装瓶。'+seq.join('、')+'。',1)
       else{save();effect();toast('已加'+i+'。按 F 继续。')}
   }]))
 }
 function arrange(){
    const yes=state.practice
    page('有求必应屋',yes?'房间里站着六具练习靶。':'几座旧钟停在不同的时刻。书堆后面隐约能看到一只高柜。',[
      [yes?'切换至藏物间':'切换至咒语练习室',()=>{
         state.practice=!yes;save();effect();toast(yes?'书堆和旧柜回来了。':'红铜星轮和六具练习靶已经就位。')
      }]])
 }
 function charm(){
    page('咒语练习 · 星轮','黄铜架上有三圈同心环。课本要求先找到光心，再让它向外扩散。',[
     ['从轮心向外描三圈',()=>{state.glow=true;note('charm','星轮亮了，光从最小的一圈向外散开。',1)}],
     ['从外圈向内描三圈',()=>{state.glow=false;save();effect();toast('光收进了轮心。按 F 再试。')}]])
 }
 function cupboard(back){
   const to=back?'有求必应屋':'古董店'
   if(!west.open()){
     west.set(true);toast('两扇柜门同时开启。');return
   }
   if(!west.ready()){toast('柜门正在开启。');return}
   page('消失柜','黄铜门扣还在微微震动。柜子深处能看见'+(back?'一排落灰的旧书。':'一扇挂着雨珠的橱窗。'),[
     ['穿过消失柜 · 前往'+to,()=>{
       state.notes.cabinet='有求必应屋和古董店的两只柜子彼此相通。';save()
       jump(back?'cabinet':'shop')
     }],
     ['合上两边的柜门',()=>{west.set(false);toast('柜门已合上。')}],
     ...back?[['翻开手记',diary]]:[['阅读门缝里的纸页',read]]
   ])
 }
 function read(){
   page('夹在书里的星图','折痕旁有一句铅笔批注。\n「先合子午圈，再看黄道。去塔上时别忘了带它。」',[
   ['收好星图',()=>note('page','取回星图。先合子午圈，再看黄道。',1)]])
 }
 function star(){
   page('天文观测 · 双环',state.notes.page?'你取出夹在书里的星图，认出了两道刻线。':'没有带星图。仪器的底座上刻着「先辨南北」四个字。',[
    ['先对齐子午圈，再读黄道环',()=>note('star','按南北方向对齐子午圈，记下了黄道刻线。',3)],
    ['先转黄道环',()=>toast('黄道还在偏移。先找出南北方向。')]])
 }
 function desk(){
   const last=Object.values(state.notes).slice(-1)[0]
   page('窗边的书桌',(last||'钢笔搁在展开的手记旁。')+'\n\n选一瓶墨水，把这一刻写下来。',inks.map((i,j)=>[i+'色墨水',()=>{state.ink=j;note('write','用'+i+'色墨水写下了今天的见闻。',3)}]))
 }
 function context(area,[x,y,z],visible,extra){
   action=null
   const w=area==='school',room=z>4.8
   function offer(msg,fn){if(!action)action=[msg,fn]}
   if(extra)offer(...extra)
   if(w){
     if(y>22&&room)offer('回床边休息',sleep)
     if(y>8&&y<22&&Math.abs(y-15)<3.8){
        if(x<.48)offer('在壁炉前读手记',()=>page('壁炉边的扶手椅','炉膛里还有余烬。棋盘上留着一盘未下完的棋。',[['在炉边坐到黄昏',()=>note('rest','在壁炉旁读完了一章。',2)],['翻看手记',diary]]))
        else offer('到书桌前写手记',desk)
     }
     if(Math.abs(x)<1.25&&y<-5.1&&z<1)offer('推开南门 · 前往礼堂前院',()=>jump('court'))
     if(z>5.2&&z<5.65&&Math.abs(x)<.79&&Math.abs(y-1.42)<1.9)offer('将楼梯转向'+(state.west?'东廊':'西廊'),()=>{state.west=!state.west;save();effect();toast('活动梯已停靠'+(state.west?'西廊':'东廊'))})
     if(x>7.3&&Math.abs(y)<4.6&&x<22)offer('魔药课 · 调制雾露',potion)
     if(x>=22)offer('读黑板配方',()=>page('本日随堂练习',formulas[(state.day-1)%3].join(' → ')+'。\n到中间一排坩埚旁练习。'))
     if(x< -50){
       if(x< -68.7&&Math.abs(y)<2.15)offer(west.open()?(west.ready()?'穿过或合上消失柜':'柜门正在开启'):'打开店内消失柜',()=>cupboard(true))
       else offer('回到店内消失柜前',()=>jump('shopDoor'))
     }else if(x< -24.6){
       if(Math.hypot(x+32.3,y-2.4)<3.94)offer(west.egg()?'合上金蛋':'将金蛋沉入水中',()=>{
          west.dive()
          if(west.egg()){
             state.notes.egg='金蛋在水中展开，四片金翼围着一颗泛蓝的珠子。';save()
          }
       })
       else offer('走到北侧池边 · 观察金蛋',()=>jump('egg'))
     }else if(x< -10.35){
       if(!state.practice&&x< -19.24&&y<1.14&&y> -4.25)offer(west.open()?(west.ready()?'穿过或合上消失柜':'柜门正在开启'):'打开消失柜',()=>cupboard(false))
       else offer(state.practice?'咒语课 · 星轮练习':'翻开旧书',state.practice?charm:read)
     }else if(x< -7.5&&Math.abs(y)<1.08)offer('切换房间陈设',arrange)
     else if(x< -3.3&&x> -7.5&&z<.24&&Math.abs(y)>2.7)offer('走到七楼双扇门前',()=>jump('threshold'))
     else if(Math.abs(x)<3.33&&y>=-5.1&&z<.24)offer('前往七楼挂毯长廊',()=>jump('seventh'))
   }else if(area==='tower'&&z>65.95)offer('对准浑天仪',star)
   else if(area==='tower'&&z<62.39&&Math.hypot(x-46.4,y-20.82)<1.54)offer('沿塔内通道返回中庭',()=>jump('cloister'))
   else if(area==='campus'){
     if(Math.hypot(x-44.656,y-11)<3.2&&Math.abs(z)<.4)offer('切换至天文塔下层',()=>jump('lower'))
     if(Math.hypot(x+32,y+29)<2.35&&Math.abs(z)<.35)offer('沿高地小径前往球场',()=>jump('trail'))
     if(Math.hypot(x+289.46,y-167)<3.6)offer('返回礼堂前院',()=>jump('court'))
     if(x< -46&&x> -74&&Math.abs(y+37)<5.3&&Math.abs(z)<.44)offer('在长桌边吃早餐',eat)
     if(Math.hypot(x+32,y+21.2)<4.7&&Math.abs(z)<1)offer('进入楼梯厅 · 教室与宿舍',()=>jump('south'))
     if(Math.abs(y-255)<28&&Math.abs(x+284)<77&&Math.abs(z-5)<1)offer('球场观察课',()=>page('球场观察','抬头看场地两端。每一侧的高杆上有几个圆环？',[['三个',()=>note('field','记下两端各三只球环的相对高度。',2)],['四个',()=>toast('再看一次，球环的高度并不相同。')]]))
   }
   $('op').hidden=!visible||!action
   if(action)$('op').textContent='F　'+action[0]
 }
 function act(){if(action&&!$('op').hidden)action[1]()}
 $('op').onclick=act
 $('daylight').onclick=()=>{state.period=(state.period+1)%4;save();effect()}
 $('book').onclick=journal
 save()
 return {state,act,context,journal,save,close}
}
