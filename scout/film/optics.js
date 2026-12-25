// HDR linear working space. Resolve MSAA before calculating ambient obscurance,
// the camera shutter and a downsampled luminance pyramid for lens scattering.
function lensPass(renderer,w,h) {
 const gl=renderer.getContext()
 if(!renderer.extensions.has('EXT_color_buffer_float'))throw Error('No HDR support')
 const samples=gl.getInternalformatParameter(gl.RENDERBUFFER,gl.RGBA16F,gl.SAMPLES)
 const depth=new T.DepthTexture(w,h,T.UnsignedIntType)
 depth.magFilter=depth.minFilter=T.NearestFilter
 const target=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,depthTexture:depth,samples:samples.includes(4)?4:samples.includes(2)?2:0})
 const halo=new T.WebGLRenderTarget(w/4,h/4,{type:T.HalfFloatType,depthBuffer:false})
 halo.texture.generateMipmaps=true;halo.texture.minFilter=T.LinearMipmapLinearFilter
 const ortho=new T.OrthographicCamera(-1,1,1,-1,0,2),plane=new T.PlaneGeometry(2,2)
 const u={source:{value:target.texture},glow:{value:halo.texture},zbuf:{value:depth},pixel:{value:new T.Vector2(1/w,1/h)},clip:{value:new T.Vector2()},invLens:{value:new T.Vector2()},worldFromEye:{value:new T.Matrix4()},prev:{value:new T.Matrix4()},strength:{value:1},ride:{value:0},blur:{value:0},localAO:{value:1}}
 function quad(frag) {
   const m=new T.ShaderMaterial({depthWrite:false,depthTest:false,uniforms:u,vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:frag})
   const mesh=new T.Mesh(plane,m);mesh.frustumCulled=false;return mesh
 }
 const small=quad(`
   varying vec2 vUv;uniform sampler2D source;uniform vec2 pixel;
   vec3 highlight(vec2 off){
     vec3 a=max(vec3(0.),texture2D(source,vUv+off*pixel).rgb);
     float y=max(a.r,max(a.g,a.b));
     return a*smoothstep(.46,1.37,y)*min(1.,6./max(y,.001));
   }
   void main(){gl_FragColor=vec4(.25*(highlight(vec2(-1.,-1.))+highlight(vec2(1.,1.))+highlight(vec2(1.,-1.))+highlight(vec2(-1.,1.))),1.);}`)
 const full=quad(`
   varying vec2 vUv;uniform sampler2D source,glow,zbuf;
   uniform vec2 pixel,clip,invLens;
   uniform mat4 prev,worldFromEye;
   uniform float strength,ride,blur,localAO;
   vec3 pos(vec2 q,float d){return vec3((2.*q-1.)*invLens,-1.)*clip.x/(1.-d*(1.-clip.x/clip.y));}
   vec3 viewAt(vec2 q){return pos(q,texture2D(zbuf,q).r);}
   vec3 tangent(vec3 p,vec2 t){
     vec3 a=viewAt(vUv+t)-p,b=p-viewAt(vUv-t);return abs(a.z)<abs(b.z)?a:b;
   }
   vec3 rad(vec2 d,float n){
     vec2 a=d*pixel,b=vec2(-d.y,d.x)*pixel;
     return .25*(textureLod(glow,vUv+a,n).rgb+textureLod(glow,vUv-a,n).rgb+textureLod(glow,vUv+b,n).rgb+textureLod(glow,vUv-b,n).rgb);
   }
   void main(){
     float z=texture2D(zbuf,vUv).r;
     vec3 p=pos(vUv,z);
     float met=-2.*p.z*invLens.y*pixel.y;
     vec3 c=texture2D(source,vUv).rgb;
     vec3 core=c;
     vec4 q=prev*vec4(vUv*2.-1.,2.*z-1.,1.);
     vec2 speed=(q.xy/max(.15,q.w)*.5+.5-vUv)/pixel;
     float m=length(speed);
     float stabilise=1.-ride*(1.-smoothstep(1.46,1.82,-p.z));
     vec2 vel=speed*(min(blur,55./max(.1,m))*stabilise);
     if(dot(vel,vel)>1.44){
       vec2 stepv=vel*pixel*.0555556;
       vec3 sum=c;
       float denom=1.;
       for(int j=1;j<=9;j++){
         vec2 a=float(j)*stepv;
         float w=1.-.23*float(j)/9.;
         sum+=w*(texture2D(source,vUv-a).rgb+texture2D(source,vUv+a).rgb);
         denom+=w*2.;
       }
       c=sum/denom;
     }
     if(-p.z<160.){
       vec3 n=normalize(cross(tangent(p,vec2(pixel.x,0.)),tangent(p,vec2(0.,pixel.y)))+vec3(0.,0.,1.e-13));
       vec2 dir=vec2(.983,.183);
       float radius=min(112.,(.58+.012*min(60.,-p.z))/max(.00001,met));
       float ao=0.;
       for(int i=0;i<13;i++){
         float k=(float(i)+.5)/13.;
         vec3 v=viewAt(vUv+floor((1.7+k*k*radius)*dir+.5)*pixel)-p;
         float d2=dot(v,v);
         ao+=max((dot(n,v)-.002-.26*met)*inversesqrt(d2+1.e-8)-.075,0.)*max(0.,1.-d2/(.4+min(130.,-p.z)*.018));
         dir=mat2(-.737369,.67549,-.67549,-.737369)*dir;
       }
       c*=1.-clamp(.174*ao*localAO,0.,.51)*(1.-smoothstep(.36,1.34,dot(c,vec3(.2126,.7152,.0722))));
     }
     // Two scattering radii plus a very faint warm aureole. No LDR white veil.
     vec3 a=rad(vec2(4.4,1.7),.65);
     vec3 b=rad(vec2(9.,-15.),2.16);
     vec3 d=rad(vec2(42.,26.),3.69);
     c+=strength*(.087*a+vec3(.116,.092,.079)*b+vec3(.094,.069,.051)*d);
     vec2 edge=(vUv-.5)*vec2(1.06,.89);
     c*=1.013-.58*dot(edge,edge);
     gl_FragColor=vec4(max(c,vec3(0.)),1.);
     #include <tonemapping_fragment>
     // A cooler toe, restrained earth pigments, a soft pewter shoulder.
     float Y=dot(gl_FragColor.rgb,vec3(.2126,.7152,.0722));
     float warmKey=smoothstep(.08,.34,gl_FragColor.r-gl_FragColor.b);
     vec3 body=mix(vec3(Y),gl_FragColor.rgb,.66+.19*warmKey);
     float toe=1.-smoothstep(.017,.16,Y);
     body=body*mix(vec3(.919,1.,1.016),vec3(1.004,.996,.897),smoothstep(.078,.53,Y));
     body=body*(.945+.071*smoothstep(.02,.21,Y)) + vec3(.0011,.0028,.0033)*toe;
     body*=1.-.12*smoothstep(.39,1.02,Y);
     gl_FragColor.rgb=body;
     #include <colorspace_fragment>
   }`)
 let last='',old=new T.Matrix4(),pv=new T.Matrix4(),test=false
 console.log('Main image',w,h,'MSAA',target.samples)
 return function draw(f,seen){
   camera.updateMatrixWorld(true)
   pv.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
   const step=f.i-seen
   if(last===f.id&&step===1)u.prev.value.multiplyMatrices(old,pv.clone().invert())
   else u.prev.value.identity()
   last=f.id;old.copy(pv)
   u.worldFromEye.value.copy(camera.matrixWorld)
   u.clip.value.set(camera.near,camera.far)
   u.invLens.value.set(1/camera.projectionMatrix.elements[0],1/camera.projectionMatrix.elements[5])
   u.ride.value=f.ride?1:0;u.blur.value=f.wing?.43:.49
   u.strength.value=f.id==='continuous'?(.61-.395*f.room+.24*f.school+.58*T.MathUtils.smootherstep(f.i/60,105,119)):f.wing?.78:f.light===5?.94:f.blue?1.29:.55
   u.localAO.value=f.wing?1.06:.95*T.MathUtils.smootherstep(camera.position.y,-37.07,-36.19)
   renderer.setRenderTarget(target)
   if(!test&&gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('UHD framebuffer')
   test=true;renderer.render(scene,camera)
   renderer.setRenderTarget(halo);renderer.render(small,ortho)
   renderer.setRenderTarget(null);renderer.render(full,ortho)
 }
}
