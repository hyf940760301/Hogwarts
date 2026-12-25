const fs = require('node:fs')
const path = require('node:path')
const root = path.resolve(__dirname, '..')
const source = name => fs.readFileSync(path.join(__dirname, name), 'utf8')
const views = JSON.parse(source('panorama.views.json'))
const maps = views.map(({file}, i) => {
  if (!file.startsWith(String(i+1).padStart(2,'0')+'_')) throw Error('Unexpected station order '+file)
  const jpeg = fs.readFileSync(path.join(root, 'panorama', file+'.jpg'))
  if (jpeg.readUInt16BE(0) !== 0xffd8 || jpeg.readUInt16BE(jpeg.length-2) !== 0xffd9) {
    throw Error('Incomplete JPEG '+file)
  }
  return 'data:image/jpeg;base64,' + jpeg.toString('base64')
})
const compiled = require('esbuild').buildSync({
  entryPoints:[path.join(__dirname,'panorama.js')],
  nodePaths:require.resolve.paths('three'),
  bundle:true, write:false, minify:true, format:'iife',
  target:['es2021'], legalComments:'inline'
}).outputFiles[0].text
const page = source('panorama.template.html')
  .replace('__DATA__', () => JSON.stringify({views, maps}).replace(/</g,'\\u003c'))
  .replace('__CODE__', () => '/*'+source('THREE-LICENSE.txt')+'*/\n'+compiled.replace(/<\/script/gi,'<\\/script'))
fs.writeFileSync(path.join(root,'Panorama.html'),page)
