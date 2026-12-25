// All distances in metres. Correct the spring line without touching furniture,
// wainscot, the entry arch or the established floor and human eye level.
function dressHall({model,clock,T,fire}){
  if(fire)fire.visible=false
  let seed=839157
  const random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296)
  const size=512,raw=new Float32Array(size*size),field=new Uint8Array(size*size*4)
  // Periodic fBm in independent channels, derivative-filtered by the GPU.
  for(let c=0;c<4;c++){
    raw.fill(0)
    for(let r=4,weight=.485;r<=512;r*=2,weight*=.583){
      const f=Float32Array.from({length:r*r},random),mask=r-1
      for(let y=0;y<size;y++){
        const b=y*r/size,j=Math.floor(b),v=(b-j)**2*(3-2*(b-j)),l=j*r,m=((j+1)&mask)*r
        for(let x=0;x<size;x++){
          const a=x*r/size,i=Math.floor(a),u=(a-i)**2*(3-2*(a-i)),k=(i+1)&mask
          raw[y*size+x]+=weight*((f[l+i]*(1-u)+f[l+k]*u)*(1-v)+(f[m+i]*(1-u)+f[m+k]*u)*v)
        }
      }
    }
    for(let i=0;i<raw.length;i++)field[i*4+c]=Math.min(255,Math.max(0,(raw[i]-.543)*335+129))
  }
  const weather=new T.DataTexture(field,size,size,T.RGBAFormat)
  weather.wrapS=weather.wrapT=T.RepeatWrapping;weather.magFilter=T.LinearFilter
  weather.minFilter=T.LinearMipmapLinearFilter;weather.generateMipmaps=true;weather.needsUpdate=true
  const storm=new T.ShaderMaterial({side:T.DoubleSide,name:'Carved oak • enchanted ridge',
    uniforms:{wTime:clock,banks:{value:weather}},
    vertexShader:`
      varying vec3 skyP;
      #include <clipping_planes_pars_vertex>
      void main(){
        skyP=(modelMatrix*vec4(position,1.)).xyz;
        vec4 mvPosition=modelViewMatrix*vec4(position,1.);
        gl_Position=projectionMatrix*mvPosition;
        #include <clipping_planes_vertex>
      }`,
    fragmentShader:`
      varying vec3 skyP;
      uniform sampler2D banks;
      uniform float wTime;
      #include <clipping_planes_pars_fragment>
      float hash21(vec2 v){
        vec3 z=fract(vec3(v.xyx)*vec3(.1031,.103,.0973));z+=dot(z,z.yzx+31.32);
        return fract((z.x+z.y)*z.z);
      }
      float points(vec2 v,float t){
        vec2 cell=floor(v);
        float n=hash21(cell);
        vec2 d=fract(v)-(.19+.62*vec2(hash21(cell+.31),hash21(cell-.19)));
        float r=length(d);
        float px=clamp(fwidth(v.x),.004,.22);
        float lum=pow(n,9.)*(.85+.15*sin(t*2.+n*669.));
        return smoothstep(.84,.90,n)*lum*(1.-smoothstep(.014,.030+px,r))*.018/max(px,.019);
      }
      void main(){
        #include <clipping_planes_fragment>
        vec3 d=normalize(skyP-cameraPosition);
        vec2 sight=d.xz/max(.11,d.y);
        float t=wTime;
        // Soft incident light beneath the ridge.
        vec3 key=normalize(vec3(-.315,1.,.065));
        float cosine=max(0.,dot(d,key));
        float aureole=pow(cosine,13.);
        vec3 sky=mix(vec3(.023,.05,.105),vec3(.003,.011,.036),max(0.,d.y));
        sky+=vec3(.132,.216,.295)*pow(cosine,58.)+vec3(.042,.055,.071)*aureole;
        sky+=vec3(.8,1.02,1.31)*(points(sight*29.,t)+.3*points(sight*65.+.57,t));
        vec2 q=(skyP.xz-vec2(-62.,37.))*vec2(.096,.21)+sight*.084;
        vec2 drift=vec2(-.014,.0085)*t;
        vec4 cirrus=texture2D(banks,q*vec2(.9,1.8)+drift*.45);
        float sheen=smoothstep(.35,.77,cirrus.r*.7+.3*cirrus.b);
        sky=mix(sky,vec3(.149,.21,.29)*(.53+.56*aureole),sheen*.21);
        vec3 sum=vec3(0.);
        float tau=1.;
        float light=0.;
        for(int k=0;k<12;k++){
          float f=(float(k)+.5)/12.;
          vec2 v=q*(1.23+.37*f)+drift+f*vec2(.07,.038);
          vec4 body=texture2D(banks,v);
          vec4 fine=texture2D(banks,v*3.18+body.bg*.20+vec2(.0012*t,-.09*f));
          float wisps=texture2D(banks,v*8.7+fine.rg*.39+drift*.63).r;
          float coverage=.131*(wisps-.5)+body.r*.92+body.a*.08+.103*(body.g-.5)
                  +.315*(fine.r-.5)+.167*(fine.b-.5);
          float density=smoothstep(.51,.725,coverage-.82*(f-.5)*(f-.5)-.167*pow(cosine,41.));
          float rim=1.-smoothstep(.533,.742,coverage);
          float trans=exp(-density*.91);
          float flash=.032*pow(max(0.,cos(t*2.14-3.63)),14.);
          float silver=(.013+.28*f*f+.296*rim*rim+flash)*(.81+.36*wisps)*(.72+1.11*aureole);
          vec3 cloud=vec3(.014,.019,.032)+vec3(.45,.617,.71)*silver*(.56+.75*body.b);
          sum+=cloud*(1.-trans)*tau;
          light+=rim*(1.-trans)*tau;
          tau*=trans;
        }
        vec3 rgb=sum+sky*tau+vec3(.012,.021,.037)*light;
        /*weather override*/
        // Opaque gabled soffit, in building coordinates. Only the silvering
        // changes with weather. Clipped at the edge of the central ridge panel.
        float x=skyP.x+62., h=abs(skyP.z-37.), s=h*2.20366;
        float sideId=step(37.,skyP.z);
        vec2 boards=vec2(x/.237,s/3.8);
        boards.y+=floor(boards.x)*.381;
        vec2 fid=floor(boards)+sideId*47.;
        vec2 part=fract(boards);
        vec2 ends=min(part,1.-part)*vec2(.237,3.8);
        float widthAA=min(.12,max(.002,fwidth(x)*.64));
        float shade=hash21(fid);
        float grainDist=texture2D(banks,vec2(x*.137,s*.045)+shade*.093).b;
        vec2 driftUV=vec2(x*.43+grainDist*.058,s*.029)+shade;
        vec4 pores=texture2D(banks,driftUV*vec2(3.15,1.02));
        float burl=texture2D(banks,driftUV*vec2(8.4,.83)+pores.bg*.017).a;
        float grain=.67+.33*shade+.5*(pores.g-.5)+.29*(pores.r-.5)+.39*(burl-.5);
        float seam=smoothstep(.001,.004+widthAA,min(ends.x,ends.y));
        float edge=smoothstep(.011,.023+widthAA,ends.x);
        float bx=abs(fract(x/1.186+.5)-.5)*1.186;
        float by=min(min(abs(h-.275),abs(h-1.888)),min(abs(h-3.613),abs(h-5.16)));
        float occlusion=(.49+.51*smoothstep(.07,.27,bx))*(.45+.55*smoothstep(.057,.27,by));
        vec3 wood=vec3(.067,.031,.014)*grain*(.31+.69*seam)*(.74+.26*edge)*occlusion;
        wood*=.63+.54*smoothstep(.22,4.92,h);
        wood+=vec3(.0033,.0051,.0061);
        float band=min(abs(bx-.151),abs(by-.18));
        float gilt=(1.-smoothstep(.003,.008+widthAA,band))*.0065/max(.0065,widthAA);
        vec2 flower=vec2(bx-.232,(by-.23)*1.93);
        float angle=atan(flower.y,flower.x);
        float star=1.-smoothstep(.016,.021+widthAA,length(flower)-.042*pow(abs(cos(angle*4.)),3.));
        wood+=vec3(.27,.139,.046)*(.46+.54*pores.g)*(gilt*.42+star)*occlusion;
        vec2 centralOval=vec2(x/11.6,h/2.);
        float r=length(centralOval);
        float veil=1.-smoothstep(.56,1.,r+.14*(pores.r-.5));
        // Clouds are a moving luminous wash over the timber, no sky hole.
        vec3 luminance=vec3(dot(rgb,vec3(.2126,.7152,.0722)));
        vec3 silver=mix(luminance,rgb,.53)*vec3(.515,.715,.86)+vec3(.013,.023,.035);
        vec3 finish=wood*(1.-.61*veil)+silver*veil*(.52+.48*seam)*(.76+.24*grain);
        gl_FragColor=vec4(max(finish,vec3(.0)),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`})
  const candleBase=[5.98028, 6.18197, 5.75756, 6.67553, 7.18545, 8.01844, 6.57706, 6.45647, 8.03906, 3.74333, 6.10912, 4.87291, 5.38998, 4.48524, 6.42345, 6.2871, 8.11782, 6.35253, 6.43094, 4.85016, 5.58342, 4.67073, 6.26158, 6.59502, 5.93452, 5.45289, 6.49245, 6.41925, 5.39692, 6.74257, 5.40977, 5.61374, 5.1705, 6.20407, 4.55857, 4.09233, 6.91157, 4.35455, 5.82116, 5.11193, 6.77224, 5.56287, 6.00272, 4.84231, 6.31909, 6.9035, 3.73658, 5.75381, 6.23369, 5.60682, 6.45099, 5.18518, 6.4573, 5.24566, 6.22984, 5.78927, 6.45373, 6.98392, 6.26044, 6.55768, 8.12652, 7.05982, 4.65249, 5.22824, 4.07644, 4.8024, 5.52033, 6.02441, 5.11156, 8.13019, 7.29253, 6.70648, 6.66807, 5.7479, 5.91924, 6.68858, 7.55463, 5.73594, 5.64456, 5.52888, 6.30868, 4.35954, 4.56507, 5.77176, 6.31798, 5.04591, 5.31748, 4.5738, 7.18365, 7.47884, 4.99145, 6.21017, 5.7398, 5.97967, 5.57746, 5.85031, 7.63723, 7.50949, 5.17688, 5.97735, 6.04969, 8.31301, 5.62936, 5.65061, 6.96719, 5.81501, 4.36761, 6.83005, 4.8801, 4.71613, 7.91399, 5.10321, 5.09823, 5.61328, 4.61476, 5.72178, 5.15561, 7.33191, 6.24246, 4.96496, 4.52931, 3.70364, 3.65527, 7.24571, 5.05386, 6.79171, 7.77637, 4.69949, 8.12411, 6.63535, 7.04352, 5.34473, 5.17163, 4.44676, 5.72674, 5.44075, 6.04956, 8.52074, 5.74386, 7.46782, 5.29641, 6.77731, 5.56613, 4.13405, 6.55107, 5.54716, 7.23971, 7.46092, 7.89077, 7.18556, 5.5686, 4.97478, 5.33909, 3.68496, 8.03656, 5.5791, 8.6102, 7.5879, 5.97002, 7.42909, 7.90331, 6.4327, 3.88433, 7.26376, 6.02044, 6.42203, 3.76102, 4.89225, 5.59979, 6.30928, 6.50498, 6.9205, 5.422, 5.80924, 6.30683, 4.89936, 6.54625, 4.23874, 4.94962, 6.79494, 8.04076, 8.04477, 6.09616, 6.81727, 5.05005, 5.55947, 6.19597, 5.55691, 5.51371, 7.86307, 5.89264, 6.73953, 7.00468, 5.38135, 5.9451, 5.78169, 4.16068, 5.05308, 4.62376, 6.12355, 7.58009, 5.84915, 6.56267, 6.32651, 5.44857, 8.73821, 6.98806, 3.63429, 5.27228, 7.05479, 5.14142, 7.34259, 7.80557, 4.7332, 8.83267, 5.39491, 3.9502, 6.3516, 4.22209, 5.79341, 5.36592, 7.38479, 7.93208, 5.82055, 6.0139, 5.86692, 5.36286, 5.39436, 7.80854, 4.07418, 5.56813, 6.55948, 7.45454, 6.29872, 4.07014, 6.99857, 6.09104, 6.002, 6.083, 4.70703, 6.44763, 5.62457, 6.1065, 5.90953, 6.41763, 5.40477, 7.83876, 7.07907, 4.84875, 6.49534, 6.42433, 6.54772, 7.02975, 6.0761, 6.88461, 6.44499, 6.22122, 5.33256, 7.78108, 5.4029, 5.21501, 6.57599, 4.69758, 5.6187, 6.27228, 5.92206, 7.65724, 7.32162, 4.73624, 5.77332, 5.77888, 6.21852, 7.32502, 4.95042, 4.43432, 4.45117, 4.55637, 6.25509, 7.3115, 6.74226, 8.34532, 7.21841, 7.05673, 5.00832, 5.96562, 4.78954, 5.58598, 4.51642, 5.46537, 5.30625, 6.75329, 5.89766, 7.43978, 4.32464, 6.01128, 7.24818, 6.70802, 7.50488, 5.11474, 6.37337, 5.13088, 7.38805, 4.79506, 5.96281, 4.4126, 4.79316, 5.78932, 5.5867, 4.87867, 7.89012, 4.77967, 5.63617, 5.98786, 5.3803, 4.99866, 4.83938, 6.95414, 4.19109, 4.22603, 7.27471, 7.04623, 6.05617, 7.36037, 7.51606, 6.90982, 5.89978, 5.73545, 5.39774, 4.74487, 5.28449, 6.64386, 5.27306, 6.14975, 4.82836, 5.43909, 6.17527, 6.10165, 5.37662, 6.02641, 7.8184, 8.24918, 5.51135, 7.69884, 4.81238, 5.67159, 6.76701, 5.23311, 6.69172, 4.98766, 5.8491, 3.91876, 6.79668, 4.07033, 4.74596, 6.2488, 4.8909, 5.47358, 6.64341, 6.20105, 6.18524, 5.16108, 5.37547, 7.10861, 4.85656, 4.81963, 7.26561, 8.05676, 5.78438, 9.08475, 4.80854, 8.04604, 7.15201, 7.22868, 7.18189]
  const cand=new Map()
  model.traverse(o=>{
    if(!o.isMesh)return
    const key=(o.parent?.name.match(/^[A-Z]\d\d/)||o.name.match(/^[A-Z]\d\d/)||[])[0]
    const m=o.material
    if(key==='H17'){
      if(m.name==='starlight'){o.visible=false;o.layers.set(5);return}
      if(m.name==='skyvault'){o.material=storm;o.orig=storm;o.castShadow=false}
    }
    if(/^H/.test(key)&&m.name==='flame'){
      if(!cand.has(m)){
        const light=m.clone();light.name='candlelight'
        light.emissive.setRGB(1,.398,.075);light.emissiveIntensity=4.25;light.color.setRGB(.5,.167,.037)
        light.onBeforeCompile=s=>{
          s.uniforms.wTime=clock
          s.vertexShader='varying vec3 wick;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nwick=position;')
          s.fragmentShader='uniform float wTime;varying vec3 wick;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
            float h=dot(floor(wick*2.),vec3(.67,1.31,3.09));
            totalEmissiveRadiance*=.99+.055*sin(h+wTime*6.4)+.041*cos(h*3.3+wTime*11.1);`)
        }
        light.customProgramCacheKey=()=>'wax-live-03'
        cand.set(m,light)
      }
      o.material=o.orig=cand.get(m)
    }
    if(!['C01','C02','C03','C28','C29','C30','C31','H03','H04','H06','H16','H17','H14'].includes(key))return
    let g=o.geometry.clone()
    const pos=g.attributes.position
    for(let i=0;i<pos.count;i++){
      const y=pos.getY(i)
      if(key==='H14'){
        // Quantise by candle position, so the wick and wax share the same displacement.
        const x=pos.getX(i),z=pos.getZ(i)
        const station=Math.round((x+77.31)/.945)
        const rank=Math.round((37-z)/.825)
        const id=station*11+rank+5
        const dz=2.12+.32*(candleBase[id]-5.4)
        pos.setY(i,y+(Number.isFinite(dz)?dz:2.12))
      }else if(y>6)pos.setY(i,6+(y-6)*1.18)
    }
    g.computeBoundingSphere();g.computeBoundingBox();o.geometry=g
  })

  return storm
}
export { dressHall }
