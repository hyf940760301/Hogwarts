// Run the same geometry queries as the browser, with images and renderer omitted.
const esbuild=require('esbuild'),path=require('node:path')
const code=esbuild.buildSync({entryPoints:[path.join(__dirname,'test-paths.js')],bundle:true,platform:'node',format:'cjs',nodePaths:require.resolve.paths('three'),write:false}).outputFiles[0].text
new Function('require','__dirname',code)(require,__dirname)
