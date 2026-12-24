const fs=require('fs'),assert=require('assert');
let ctx={angle:{value:.1},phase:{value:.5},map:{},value:{},plot:{},deg:{},ph:{},pct:{}};
let document={getElementById:(id)=>ctx[id]};
eval(fs.readFileSync('GZ_disc.html','utf8').split('<script>')[1].split('</script>')[0]);
let d=JSON.parse(fs.readFileSync("geometry_and_toys.json","utf8").replace(/^\uFEFF/,''));
for(const a of [.08,.1,.116,.12,.14,.15,.2]){let m=metrics(a,.5);assert(Math.abs(m.fraction-d.disk_geometry[String(a)].fraction_of_torus_covered)<1e-10)}
for(const [i,v] of [0,.5].entries()){setVal("phase",v);assert(ctx.value.textContent.includes(d.synthetic_phase_01deg.at_centers_v0_and_vhalf[i].toFixed(3)))}
for(let a=0;a<=300;a++) {setVal('angle',a*.001);assert(!ctx.map.innerHTML.includes('NaN'));assert(!ctx.plot.innerHTML.includes('NaN'));assert(metrics(a/1000,.5).fraction<=1)}
console.log("PASS: Node "+process.version+", 301 slider positions generated, seven fractions plus two end phases checked against Python. No live browser rendering check.")
