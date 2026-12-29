// Run at the repository root with Node 24. No network, user configurations or live databases.
import {execFileSync} from 'node:child_process'
import {readFileSync, readdirSync, existsSync} from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {gunzipSync, brotliDecompressSync} from 'node:zlib'
const read=p=>readFileSync(p,'utf8')
const json=p=>JSON.parse(read(p))
const git=(...args)=>execFileSync("git",args,{encoding:"utf8",maxBuffer:32*1024*1024})
const base="4ae109a49fbe7165f2fe8437cb6c3f510328c7a1"
const source=p=>git("show",base+":"+p)
const native="apps/native/"
const crates=native+"crates/compound-design-"
const app=native+"apps/compound-design/"
const server=crates+"server/"
const contract=(p,tokens)=>{
 const s=read(p)
 for(const token of tokens) assert.ok(s.includes(token),p+" requires "+token)
}
assert.equal(read("LICENSE").replaceAll("\r",""),source("LICENSE").replaceAll("\r",""))
contract(server+"src/lib.rs",['"serverInfo": { "name": "compound-design"','"Compound Design Dev"','"Compound Design"','127.0.0.1:4200','127.0.0.1:4201','compound-design://design/','origin != capture::ORIGIN'])
contract(crates+"db/src/lib.rs",['"COMPOUND_DESIGN_DATA_DIR"','"compound-design.db"','"Compound Design"'])
contract(crates+"setup/src/lib.rs",['SERVER_NAME: &str = "compound-design"','SKILL_NAME: &str = "compound-design-guide"'])
contract("skills/compound-design-guide/agents/openai.yaml",['"compound-design"','127.0.0.1:4200/mcp'])
contract(crates+"updates/src/lib.rs",['"design.compound.desktop"','"https://github.com/danilodoamarall/dessnsheet/releases"','option_env!("COMPOUND_DESIGN_UPDATE_PUBLIC_KEY")','None => ""'])
contract(crates+"mcp-launcher/src/main.rs",['"Compound Design.exe"','"compound-design"'])
contract(app+"icons/compound-design.rc",['"ProductName", "Compound Design"','"Compound Design.exe"'])
contract(app+"Cargo.toml",['name = "compound-design"','name = "compound_design"'])
// Changing a filename alone leaves the OpenType family exposed to the text engine.
for(const [path,family] of [
 [app+'fonts/CompoundDesignInterfaceCJK.otf','Interface CJK'],
 [crates+'render/fonts/compound-design-canvas-sans.ttf','Canvas Sans'],
 [crates+'render/tests/svg_parity/glyphs.ttf','Test Glyphs']
]){
 const bytes=readFileSync(path)
 const utf16be=s=>Buffer.from(s,'utf16le').swap16()
 assert.ok(bytes.includes(utf16be('Compound Design '+family)),path+' missing family name')
 assert.ok(!bytes.includes(utf16be('Sheet '+family)),path+' still advertises the old family')
}
const manifest=json('extensions/browser-capture/manifest.json')
const id=createHash("sha256").update(Buffer.from(manifest.key,'base64')).digest('hex').slice(0,32).replace(/./g,d=>String.fromCharCode(97+parseInt(d,16)))
contract(server+'src/capture.rs',['"chrome-extension://'+id+'"'])
const specs=json(server+'src/tools.json')
const original=JSON.parse(source(native+'crates/sheet-server/src/tools.json'))
// Documentation can change. Compare every machine-readable field of the tool schemas.
const shape=s=>JSON.parse(JSON.stringify(s,(key,value)=>['description','note','title','examples'].includes(key)?undefined:value))
assert.deepEqual(shape(specs),shape(original))
const ops=specs.flatMap(t=>(t.operations||[]).map(op=>t.name+'.'+op.op))
const members=[...read(native+'Cargo.toml').matchAll(/^  "((?:crates|apps)\/[^"]+)",/gm)].map(m=>m[1])
const previous=[...source(native+'Cargo.toml').matchAll(/^  "((?:crates|apps)\/[^"]+)",/gm)].map(m=>m[1].replace('/sheet','/compound-design'))
assert.deepEqual(members,previous)
const lock=read(native+'Cargo.lock')
for(const member of members){
 const pkg=read(native+member+"/Cargo.toml").match(/^\[package\]\s+name = "([^"]+)"/m)[1]
 assert.ok(pkg.startsWith("compound-design") && lock.includes('name = "'+pkg+'"'),pkg)
}
const langs=readdirSync(app+'i18n/app').filter(f=>f.endsWith('.json'))
for(const lng of langs){
 const messages=json(app+'i18n/app/'+lng)
 const old=JSON.parse(source(native+'apps/sheet/i18n/app/'+lng))
 assert.equal(Object.keys(messages).length,Object.keys(old).length,lng+" message count changed")
 assert.doesNotMatch(JSON.stringify(messages),/\bSheet\b|dipxsy\.app|DeepanshuMishraa|chromewebstore\.google\.com|:410[01]\b/,lng)
}
for(const file of ['sheet.png','social.jpg','sheet-web-capture-privacy.txt']) assert.equal(existsSync('apps/site/public/'+file),false,'Archived asset in public directory: '+file)
const paths=git('ls-files','-z').split('\0').filter(Boolean)
const forbidden=/usesheet[.]xyz|CARGO_BIN_EXE_sheet|mcp__sheet__|data-sheet\b|useSheetEffect|useSheetRef|SheetPrototype|DeepanshuMishraa\/sheet|(?:web\.)?sheet\.dipxsy\.app|\bsheet:\/\/|X-Sheet-|\bSHEET_(?:DATA_DIR|MCP_ADDR|SQLITE_PATH)\b|ajploeopenkcmndaloiimakhbmdcbceg|RWSK\/r2755JEvave|127\.0\.0\.1:410[01]\b|\bdesign\.sheet\b/i
const problems=[]
for(const p of paths){
 if(!/^(apps\/(native\/(crates|apps|scripts)|site|web)|extensions|skills|\.github)\//.test(p)||!/(\.(?:rs|js|mjs|ts|tsx|toml|html|json|jsonc|plist|sh|py|ya?ml|rc)|SKILL.md)$/.test(p)||!existsSync(p)) continue
 const hit=read(p).match(forbidden)
 if(hit)problems.push(p+' '+hit[0])
}
assert.deepEqual(problems,[],'Check operational references')
console.log(JSON.stringify({base,members:members.length,tools:specs.map(t=>t.name),groupedOperations:ops.length,standalone:specs.filter(t=>!t.operations?.length).length,totalActions:ops.length+specs.filter(t=>!t.operations?.length).length,languages:langs,extensionId:id,operationalMatches:problems.length},null,2))
if(process.argv.includes('--artifacts')){
 for(const [file,inflate] of [['app.js.gz',gunzipSync],['app.wasm.br',brotliDecompressSync]]){
  const decoded=inflate(readFileSync(server+'web/'+file)).toString('latin1')
  const match=decoded.match(/sheet-token|X-Sheet-|web\.sheet\.dipxsy\.app|crates\/sheet-render|Sheet needs a secure|Sheet designs hold/)
  assert.ok(!match,file+' contains legacy product strings. Rebuild with apps/native/scripts/build-web.sh')
  assert.ok(decoded.includes('Compound Design'),file+' lacks product name')
 }
}
