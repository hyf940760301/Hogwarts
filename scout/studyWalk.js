// Positions and look points are world metres in Blender coordinates.
const studyStops=[
 ['study','校长办公室',[-102.64,19.97,31.8],[-109.28,19.32,33.44],'campus'],
 ['basin','冥想盆',[-106.09,19.81,31.85],[-107.68,19.55,33.064],'campus'],
 ['memory','记忆柜',[-108.42,18.28,31.85],[-109.47,17.17,33.59],'campus'],
 ['studyLibrary','藏书室',[-109.15,13.37,31.82],[-109.15,9.35,34.19],'campus'],
 ['studySpiral','石旋梯',[-115.285,18.815,31.81],[-118.07,19.97,36.298],'campus'],
 ['studyUpper','上层书廊',[-119.68,19.97,34.962],[-118.07,19.97,36.298],'campus']
]
const inStudy=home=>studyStops.some(stop=>stop[0]===home)
function studyGround(x,y,z=31.8){
 const d=(X,Y)=>Math.hypot(x-X,y-Y)
 const X=x+109.15,Y=y-19.97,r=Math.hypot(X,Y)
 if(Math.hypot(X+5.844,Math.abs(Y)-2.87)<.862||Math.hypot(Math.abs(X)-2.853,Y+6.337)<.862)return null
 if(Math.hypot(X+3.155,Math.abs(Y-.28)-4.37)<.56)return null
 if(Math.hypot(X+2.11,Math.abs(Y-.28)-3.686)<.831)return null
 if(d(-107.68,19.55)<1.335)return null
 if(x< -111.45&&x> -113.54&&Math.abs(y-20.25)<2.165)return null
 if(d(-113.83,20.25)<.893||d(-106.378,24.094)<.98||d(-105.252,16.279)<.968)return null
 const u=x+109.767,v=y-16.806
 if(Math.abs(.771*u-.637*v)<2.04&&Math.abs(.637*u+.771*v-.17)<.814)return null
 if(X< -6.1){
   const a=Math.abs(Y),b=X+8.35,rho=Math.hypot(a,b)
   if(a>2.254||rho>2.27&&b<0)return null
   const q=(.92-Math.atan2(b,a))*19/2.053
   if((z>34.24||q>14&&rho>=1.42)&&Math.hypot(a,b+.57)<1.305)return null
   if(q>=0&&q<19&&rho>=1.42&&rho<=2.212){
      const h=31.8+(Math.floor(q)+1)*3.16/19
      return Math.abs(z-h)<.377?h:null
   }
   if(z>34.55)return b<-.88?34.962:null
   if(q>=0&&rho>.924||Math.hypot(a-.964,b+.024)<.402)return null
   return 31.81
 }
 if(Y< -6.1)return Math.abs(X)<2.12&&(Y>=-8.35||Math.hypot(X,Y+8.35)<2.297)?31.81:null
 if(r>6.94&&!(x>-102.9&&x< -101.17&&Math.abs(Y)<1.355))return null
 const dais=d(-112.49,20.25)
 return 31.8+(dais<2.904?.255:dais<3.09?.165:r<2.41?.058:r<5.95?.038:.017)
}
function studyAction([x,y,z]){
 if(x> -103.32)return ['返回钟楼机械室','belfry']
 if(z>34.55)return ['查看浑天球',[-118.07,19.97,36.298]]
 if(x< -114.54)return ['看向石旋梯',[-118.07,19.97,36.298]]
 if(y<14.66)return ['查看藏书廊',[-109.15,9.35,35.74]]
 if(Math.hypot(x+109.47,y-17.17)<2.44)return ['查看记忆瓶',[-109.47,17.17,33.59]]
 if(Math.hypot(x+112.49,y-20.25)<2.66)return ['查看摊开的手记',[-112.409,20.25,33.119]]
 return ['俯看冥想盆',[-107.68,19.55,33.064]]
}
function studyHint(home,foot){
 if(home==='belfry')return foot[0]< -96.3?'F · 进入校长办公室':'向西走到廊端 · F 进入校长办公室'
 return inStudy(home)?'F · '+studyAction(foot)[0]+' · 西侧石旋梯通往书廊':''
}
function studyF(home,foot,jump,focus){
 if(home==='belfry'&&foot[0]< -96.3){jump('study');return true}
 if(!inStudy(home))return false
 const target=studyAction(foot)[1]
 if(typeof target==='string')jump(target)
 else focus(target)
 return true
}
export {studyStops,inStudy,studyGround,studyHint,studyF}
