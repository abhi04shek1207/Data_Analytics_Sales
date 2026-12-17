// Run the actual embedded JS with small DOM stand-ins. Requires Node 18+.
const assert=require('node:assert/strict'),fs=require('node:fs');
const elements={}, document={querySelector:k=>elements[k]??={value:k==='input'?20:'',innerHTML:''},createElement:()=>({click(){}})};
let blob;
const URL={createObjectURL(b){blob=b},revokeObjectURL(){}};
const script=fs.readFileSync('dashboard.html','utf8').split('<script>')[1].split('</script>')[0];
eval(script+`
assert.equal(selected.length,6000);
assert.equal(sum(selected,'retained'),13291803);
assert.equal($('#scenario').textContent.includes('13,305,462.4'),true);
$('#category').value='Footwear';draw();assert.equal(selected.length,1518);
$('#region').value='East';$('#channel').value='Direct';$('#month').value='2025-05';$('#delivery').value='Late';draw();
assert.ok(selected.length);
$('#download').onclick();
$('#reset').onclick();$('input').value=100;draw();
assert.ok($('#scenario').textContent.includes('13,360,100'));
`);
blob.text().then(csv=>{
const lines=fs.readFileSync('data/orders.csv','utf8').trim().split(/\r?\n/);
assert.equal(csv,[lines[0],...lines.slice(1).filter(row=>{const x=row.split(',');return x[1].startsWith('2025-05')&&x[2]==='East'&&x[3]==='Footwear'&&x[4]==='Direct'&&+x[5]>0})].join('\n'));
console.log('Dashboard checks passed')});
