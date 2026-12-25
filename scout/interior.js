import * as T from 'three'

// One geometry pass. Retain the same depth as the colour buffer so outlines and
// contact shadows follow the actual stair pose, furniture layout and floor height.
export function interior(renderer){
  const gl=renderer.getContext(), size=new T.Vector2()
  let target,plane,material,checked=false
  const screen=new T.Scene(), ortho=new T.OrthographicCamera(-1,1,1,-1,0,2)
  const capable=renderer.extensions.has('EXT_color_buffer_float')
  let available=capable
  const samples=capable?(gl.getInternalformatParameter(gl.RENDERBUFFER,gl.RGBA16F,gl.SAMPLES)||[]):[]
  function allocate(w,h){
    const depth=new T.DepthTexture(w,h,T.UnsignedIntType)
    depth.minFilter=depth.magFilter=T.NearestFilter
    target=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,depthTexture:depth,samples:samples.includes(4)?4:samples.includes(2)?2:0})
    target.texture.generateMipmaps=true
    target.texture.minFilter=T.LinearMipmapLinearFilter
    checked=false
    material=new T.ShaderMaterial({depthWrite:false,depthTest:false,uniforms:{
        source:{value:target.texture},zbuf:{value:depth},pixel:{value:new T.Vector2()},
        invLens:{value:new T.Vector2()},clip:{value:new T.Vector2()}
      },
      vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader:`
        uniform sampler2D source,zbuf;
        uniform vec2 pixel,invLens,clip;
        varying vec2 vUv;
        vec3 positionAt(vec2 uv){
           float d=texture2D(zbuf,uv).r;
           float z=clip.x/(1.-d*(1.-clip.x/clip.y));
           return vec3((2.*uv-1.)*invLens,-1.)*z;
        }
        vec3 tangentAt(vec3 center,vec2 offset){
           vec3 a=positionAt(vUv+offset)-center,b=center-positionAt(vUv-offset);
           return abs(a.z)<abs(b.z)?a:b;
        }
        void main(){
          vec3 c=texture2D(source,vUv).rgb;
          vec3 p=positionAt(vUv);
          vec3 tx=tangentAt(p,vec2(pixel.x,0.)),ty=tangentAt(p,vec2(0.,pixel.y));
          vec3 n=normalize(cross(tx,ty)+vec3(0.,0.,1e-12));
          float pixelM=-2.*p.z*invLens.y*pixel.y;
          float radius=min(78.,.62/max(pixelM,.00001));
          float bias=.002+.25*pixelM;
          float total=0.;
          vec2 dir=vec2(.983,.183);
          vec3 scatter=vec3(0.);
          for(int i=0;i<16;i++){
            float k=(float(i)+.7)/16.;
            vec2 uv=vUv+floor((1.55+k*k*radius)*dir+.5)*pixel;
            vec3 v=positionAt(uv)-p;
            float d2=dot(v,v);
            float facing=dot(v,n)*inversesqrt(d2+1e-7);
            float falloff=max(0.,1.-d2*2.25);
            total+=max(facing-.085-bias*inversesqrt(d2+1e-7),0.)*falloff;
            vec3 b=textureLod(source,vUv+dir*pixel*(1.55+k*k*12.),1.05+2.1*k).rgb;
            scatter+=clamp(b-vec3(.88),vec3(0.),vec3(2.8));
            dir=mat2(-.737369,.67549,-.67549,-.737369)*dir;
          }
          float ao=clamp(1.-total*.147,.47,1.);
          float light=dot(c,vec3(.2126,.7152,.0722));
          c*=mix(ao,1.,smoothstep(.45,1.65,light));
          c+=scatter*.011;
          vec2 edge=vUv-.5;
          c*=1.-.32*dot(edge,edge);
          gl_FragColor=vec4(c,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`
    })
    plane=new T.Mesh(new T.PlaneGeometry(2,2),material);plane.frustumCulled=false
    screen.add(plane)
  }
  function release(){
    if(!target)return
    target.dispose();plane.geometry.dispose();material.dispose();screen.remove(plane)
    target=null
  }
  function draw(scene,camera){
    renderer.getDrawingBufferSize(size)
    const {x:w,y:h}=size
    if(!available||w*h>3400000||!w||!h)return false
    if(!target)allocate(w,h)
    if(target.width!==w||target.height!==h){target.setSize(w,h);checked=false}
    const u=material.uniforms
    u.clip.value.set(camera.near,camera.far)
    u.invLens.value.set(1/camera.projectionMatrix.elements[0],1/camera.projectionMatrix.elements[5])
    u.pixel.value.set(1/w,1/h)
    try{
      renderer.setRenderTarget(target)
      if(!checked&&gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE){
         available=false
         return false
      }
      checked=true
      renderer.render(scene,camera)
    }finally{renderer.setRenderTarget(null)}
    renderer.render(screen,ortho)
    return true
  }
  return {draw,release,available:()=>available}
}
