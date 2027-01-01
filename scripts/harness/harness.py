# -*- coding: utf-8 -*-
import json, sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.environ.get('MN_SITE') or os.path.dirname(os.path.dirname(HERE))
specs = json.load(open(os.path.join(HERE, 'specs.json'), encoding='utf-8'))
only = sys.argv[1:] if len(sys.argv) > 1 else None
if only:
    specs = [s for s in specs if s['slug'] in only]
html = '''<!DOCTYPE html><html lang="ar"><head><meta charset="utf-8"><title>selftest</title>
<style>body{font-family:monospace;background:#111;color:#ddd;font-size:13px}td,th{border:1px solid #444;padding:4px 8px}.ok{color:#3f6}.bad{color:#f66}iframe{position:fixed;left:-3000px;top:0}</style>
</head><body><h3>MN selftest</h3><table id="tbl"><tr><th>#</th><th>tool</th><th>state</th><th>ms</th><th>notes</th><th>snippet</th></tr></table>
<pre id="json">PENDING</pre>
<script>
const SPECS = __SPECS__;
const tbl=document.getElementById('tbl');
async function runOne(spec){
  return new Promise(function(resolve){
    var f=document.createElement('iframe');
    f.src=spec.slug+'.html';
    document.body.appendChild(f);
    var t0=Date.now(), settled=false;
    function done(r){ if(settled) return; settled=true; try{f.remove();}catch(e){} resolve(r); }
    f.onload=async function(){
      var w=f.contentWindow, d=f.contentDocument;
      try{
        if(spec.pre) w.eval(spec.pre);
        if(spec.fileExpr){
          var fin=d.getElementById(spec.fileInput||'file');
          if(!fin) throw new Error('missing file input #'+(spec.fileInput||'file'));
          var fle=w.eval(spec.fileExpr);
          var dt=new w.DataTransfer();
          if(Object.prototype.toString.call(fle)==='[object Array]'){ fle.forEach(function(x){dt.items.add(x);}); } else { dt.items.add(fle); }
          fin.files=dt.files;
          fin.dispatchEvent(new w.Event('change',{bubbles:true}));
        }
        if(spec.fill) for(var k in spec.fill){ var el=d.getElementById(k); if(!el) throw new Error('missing #'+k); el.value=spec.fill[k]; el.dispatchEvent(new w.Event('input',{bubbles:true})); el.dispatchEvent(new w.Event('change',{bubbles:true})); }
        if(spec.click){ var b=d.getElementById(spec.click); if(!b) throw new Error('missing btn #'+spec.click); b.click(); }
        var want=spec.wantState||'ok';
        var deadline=Date.now()+(spec.timeout||40000);
        while(Date.now()<deadline){
          var st=d.body.dataset.state;
          if(st==='ok'||st==='error') break;
          await new Promise(function(r){setTimeout(r,100);});
        }
        var st=d.body.dataset.state||'none';
        var text=d.body.innerText||'';
        var ok=(st===want), notes=[];
        if(!ok) notes.push('state='+st);
        (spec.expect||[]).forEach(function(s){ if(text.indexOf(s)<0){ ok=false; notes.push('missing: '+s); } });
        (spec.forbid||[]).forEach(function(s){ if(text.indexOf(s)>=0){ ok=false; notes.push('forbidden: '+s); } });
        if(spec.assertJS){ var r=false; try{ r=!!w.eval(spec.assertJS); }catch(e){ notes.push('assertErr:'+e.message); } if(!r){ ok=false; notes.push('assertJS false'); } }
        var o=d.getElementById('out');
        var snippet=(o?o.innerText:text).slice(0,200).replace(/\\s+/g,' ');
        done({slug:spec.slug,name:spec.name,ok:ok,ms:Date.now()-t0,notes:notes,snippet:snippet});
      }catch(e){ done({slug:spec.slug,name:spec.name,ok:false,ms:Date.now()-t0,notes:[e.message],snippet:''}); }
    };
    setTimeout(function(){ done({slug:spec.slug,name:spec.name,ok:false,ms:Date.now()-t0,notes:['load timeout'],snippet:''}); }, (spec.timeout||40000)+8000);
  });
}
(async function(){
  var res=[];
  for(var i=0;i<SPECS.length;i++){
    var r=await runOne(SPECS[i]);
    res.push(r);
    var tr=document.createElement('tr');
    tr.innerHTML='<td>'+(i+1)+'</td><td>'+r.slug+'</td><td class="'+(r.ok?'ok':'bad')+'">'+(r.ok?'PASS':'FAIL')+'</td><td>'+r.ms+'</td><td>'+r.notes.join(' | ')+'</td><td>'+r.snippet.replace(/</g,'&lt;')+'</td>';
    tbl.appendChild(tr);
  }
  var pass=res.filter(function(x){return x.ok;}).length;
  var payload='RESULT '+pass+'/'+res.length+'\\n'+JSON.stringify(res.map(function(x){return {s:x.slug,ok:x.ok,n:x.notes.join('|'),snip:x.snippet};}),null,1);
  document.getElementById('json').textContent=payload;
  document.title='DONE '+pass+'/'+res.length;
  try{ fetch('/_result',{method:'POST',body:payload}); }catch(e){}
})();
</script></body></html>'''
html = html.replace('__SPECS__', json.dumps(specs, ensure_ascii=False))
open(os.path.join(SITE, 'tools', 'ahmed', '_selftest.html'), 'w', encoding='utf-8').write(html)
print('harness for', len(specs), 'tools')
