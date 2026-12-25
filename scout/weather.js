// Additional explicit weather states for the live viewport. The film uses
// the enchanted ridge in vault.js, clocked by the frame rather than wall time.
export function skyControls(storm,clock){
  let mode={value:0},wind={value:0}
  storm.uniforms.skyMode=mode
  storm.uniforms.gust=wind
  storm.fragmentShader='uniform float skyMode;uniform float gust;\n'+storm.fragmentShader
    .replace('vec2 drift=vec2(-.014,.0085)*t;', 'vec2 drift=vec2(-.014,.0085)*t+vec2(-.023,.005)*gust;')
    .replace('float coverage=.131','float coverage=(skyMode<.5?0.:skyMode<1.5?-.031:.064)+.131')
    .replace('vec3 sum=vec3(0.);',`
        if(skyMode>.5&&skyMode<1.5){
          sky=mix(vec3(.086,.23,.46),vec3(.71,.806,.84),pow(1.-abs(d.y),1.4))+
            vec3(.97,.81,.57)*pow(cosine,37.);
        }
        if(skyMode>1.5)sky=vec3(.026,.055,.099)+vec3(.015,.028,.052)*sheen;
        vec3 sum=vec3(0.);`)
    .replace('/*weather override*/',`
       if(skyMode>.5&&skyMode<1.5){
          rgb+=vec3(.29,.307,.31)*(1.-tau)*(.65+sheen*.55);
       }
       if(skyMode>1.5){
          float cloudLight=pow(max(0.,cos(.876*t)),11.)*pow(max(0.,dot(d,normalize(vec3(-.59,1.,.145)))),6.);
          rgb*=vec3(.54,.61,.72);
          rgb+=vec3(.22,.275,.36)*cloudLight*(.35+light);
          vec2 curtain=sight*vec2(3.38,.041)+vec2(.156,-.543)*t;
          float rain=smoothstep(.45,.73,texture2D(banks,curtain).r)*smoothstep(.12,.73,sheen);
          rgb+=rain*vec3(.047,.055,.074);
       }
       /*weather override*/`)
  let prev=0
  return {change(v){mode.value=v},tick(){
    if(mode.value===2)wind.value+=Math.min(.24,clock.value-prev)
    prev=clock.value
  }}
}
