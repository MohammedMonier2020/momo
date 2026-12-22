// usage: node make_pdf.cjs FONT_DIR   (needs playwright)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');(async()=>{const d=path.join(__dirname,'../proposal');
const P=[['Bubblegum','#F7A8BE'],['Peach fizz','#FFC79E'],['Lemon foam','#FBE58F'],['Mint pop','#A9E3C2'],['Sky bubble','#A5D3F5'],['Lavender','#C9B6F0']];
let h=fs.readFileSync(d+'/proposal.html','utf8').replaceAll('FONTS','file://'+process.argv[2]).replace('PAL',P.map(p=>`<div style="background:${p[1]};border-radius:7mm;padding:11mm 4mm 3mm;font-size:12pt;line-height:1.3"><b>${p[0]}</b><br>${p[1]}</div>`).join(''));
h=h.replaceAll('.png"','.jpg"').replaceAll('../renders/','../page/');fs.writeFileSync(d+'/_t.html',h);
const b=await chromium.launch(),p=await b.newPage();await p.goto('file://'+d+'/_t.html');await p.waitForTimeout(500);await p.pdf({path:d+'/Bubble-Alphabet-Proposal.pdf',preferCSSPageSize:true,printBackground:true});await b.close();fs.unlinkSync(d+'/_t.html')})()
