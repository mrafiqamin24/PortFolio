/* Hero siang dan malam.
   Foto digambar lewat WebGL: air bergelombang, awan bergeser, matahari terbenam di balik bukit,
   langit menggelap dari titik matahari, bulan terbit, lalu lampu menyala satu per satu.
   Tanpa WebGL atau saat "kurangi gerakan" aktif, foto biasa tetap tampil. */
(function () {
  "use strict";
  var root = document.documentElement;
  var each = function (sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); };
  var moving = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var malam = function () { return root.getAttribute("data-tema") === "malam"; };
  var V = (document.currentScript && document.currentScript.src.split("?")[1]) || "";
  var BENTUK = {
    lebar: { A: 0.5, R: 0.8, E: 0.375, y0: 0.643, turun: [0.655, 0.615], air: 0.70 },
    tegak: { A: 2293 / 1290, R: 2853 / 1290, E: 560 / 2853, y0: 0.625, turun: [0.585, 0.635], air: 0.62 }
  };
  var scenes = [];

  var VERT = "attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}";
  var FRAG = [
    "precision highp float;varying vec2 v;",
    "uniform sampler2D ps,pm,pd,pa,pb,pl,pt;uniform vec2 L,surya,bulan,pusat;uniform float R,E,A,y0,t,T,geser,rad,airx,lampu;",
    "float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}",
    "float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}",
    /* satu gelombang: arah, panjang (meter), lereng. Pudar jika lebih kecil dari satu piksel. */
    "vec2 o(vec2 P,vec2 d,float l,float a,float w,float f){float k=6.2832/l;return d*a*cos(k*dot(d,P)+sqrt(9.8*k)*t*.62+w)*smoothstep(1.1,.28,f/l);}",
    "vec2 lereng(vec2 P,float f){",
    " float w=n(P*.11+t*.04)*5.,x=n(P*.31-t*.06)*7.,z=n(P*.83+vec2(t*.13,-t*.1))*7.;",
    " float g=mix(.35,1.30,n(P*.06-vec2(t*.05,t*.03))),e=mix(.25,1.2,n(P*.21+vec2(-t*.07,t*.05)));",
    " vec2 s=o(P,vec2(.24,-.97),8.3,.030,w,f)+o(P,vec2(-.36,-.93),5.1,.040,w*1.3+1.,f)+o(P,vec2(.62,-.78),3.2,.050,w*1.7+2.,f);",
    " s+=o(P,vec2(-.55,-.83),2.05,.052,x+4.,f)+o(P,vec2(.15,-.99),1.28,.050,x*1.4+w,f)+o(P,vec2(-.30,-.95),.83,.044,z+3.,f)*e;",
    " s+=(o(P,vec2(.42,-.91),.52,.036,z*1.5+x,f)+o(P,vec2(-.1,-.99),.33,.030,z*2.1,f))*e;return s*g;}",
    "void main(){",
    " vec2 px=v*L;float u=v.x,F=1.-(L.y-px.y)/(L.x*R),b=(F-E)/(1.-E);",
    " vec2 B=vec2(u,clamp(b,0.,1.));vec3 a=b<0.?vec3(1.,0.,0.):texture2D(pa,B).rgb,q=b<0.?vec3(1.,0.,0.):texture2D(pb,B).rgb;",
    " float sky=q.r,y=b-y0;vec2 of=vec2(0.);vec2 s=vec2(0.);float W=0.,far=0.;",
    " vec3 e=b<0.?vec3(0.):texture2D(pt,B).rgb;float di=e.r*32.,zona=e.g,dk=mix(.35,1.,clamp(y/(1.-y0),0.,1.));",
    /* langit bergeser pelan */
    " of+=a.r*vec2(.010*sin(t*.045+F*3.)+geser*.004,.002*sin(t*.06+u*5.));",
    " if(a.g>.02&&y>.003){",
    "  float D=9.3/y;vec2 P=vec2((u-.5)/A*D*.75,D);float f=D*D/9.3/(L.x*A)*1.4;",
    "  s=lereng(P,f);far=smoothstep(.10,.02,y);",
    "  vec2 fp=vec2(u*150.,y*1150.);",
    "  float r1=n(fp*vec2(1.,1.)+vec2(y*2600.+t*.5,-t*1.9))*.6+n(fp*2.3+vec2(-y*5200.-t*.7,-t*2.6))*.4;",
    "  float r2=n(fp*.8+vec2(-y*2200.-t*.4,-t*1.4))*.6+n(fp*1.9+vec2(y*4400.+t*.6,-t*2.1))*.4;",
    "  s+=vec2(r1-.5,r2-.5)*.085*far;",
    "  vec2 d=vec2(s.x*.085*(y+.10),s.y*.30*(y+.025));",
    "  float ok=smoothstep(.2,.75,texture2D(pa,vec2(u+d.x,b+d.y)).g)*smoothstep(.02,.4,a.g);",
    "  float redam=mix(smoothstep(2.,20.,di),smoothstep(0.,6.,di),zona);",
    "  of+=d*ok*redam*vec2(1.,1.-E);W=a.g*ok*mix(smoothstep(1.,12.,di),1.,zona);",
    " }",
    " vec2 U=vec2(u,clamp(F,.0008,1.))+of;vec2 UB=vec2(U.x,clamp((U.y-E)/(1.-E),0.,1.));",
    " float senja=smoothstep(.0,.22,T)*(1.-smoothstep(.32,.60,T));",
    " float jarak=length(px-pusat)/max(L.x,L.y);",
    " float g=smoothstep(0.,1.,(T-.11-jarak*.20)/.33);",
    " vec3 k=vec3(0.),nt=vec3(0.);",
    " if(T<.68){",
    "  vec3 d=texture2D(ps,U).rgb;",
    "  vec3 warna=mix(vec3(1.06,.76,.55),mix(vec3(1.12,.72,.52),vec3(.74,.60,.92),smoothstep(.56,.02,b)),sky);",
    "  d*=mix(vec3(1.),warna,senja)*(1.-.30*smoothstep(.05,.38,T));",
    "  float dek=exp(-pow((b-.50)/.22,2.))*(.35+.65*exp(-pow((u-surya.x/L.x)/.30,2.)));",
    "  d+=vec3(.95,.40,.12)*senja*dek*sky*.50;",
    "  d+=vec3(.9,.42,.16)*senja*W*(.10+.28*exp(-pow((u-surya.x/L.x)/.10,2.)));",
    "  k=d;",
    " }",
    " if(T>.10){",
    "  vec3 m=texture2D(pm,U).rgb;vec3 md=b<0.?m:texture2D(pd,UB).rgb;",
    "  float lt=lampu,de=q.g*.80;float ny=smoothstep(de,de+.035,lt);",
    "  ny*=1.-.55*step(.5,n(vec2(q.g*91.,t*17.)))*(1.-smoothstep(de+.04,de+.13,lt));",
    "  float api=n(vec2(t*1.3,q.g*77.));",
    "  nt=mix(m,md,a.b*(1.-ny));",
    "  nt+=nt*a.b*ny*(api-.45)*.22;",
    "  float led=q.b*ny;nt+=nt*led*(step(.5,n(vec2(floor(u*900.)*3.1+floor(b*420.)*7.7,t*3.)))-.4)*1.3;",
    "  float lum=dot(nt,vec3(.3,.5,.2)),bint=sky*smoothstep(.15,.40,lum);",
    "  nt-=nt*bint*.85*(1.-smoothstep(.42,.82,T));",
    "  nt+=nt*bint*(n(floor(v*L*.5)*.37+t*1.5)-.42)*1.2;",
    "  k=T<.68?mix(k*mix(vec3(1.),vec3(.15,.19,.33),g),nt,smoothstep(.40,1.,g)):nt;",
    " }",
    /* air: bidang gelombang memantulkan langit, dan kilau matahari atau bulan */
    " if(W>.01){",
    "  vec3 lang=mix(mix(vec3(.60,.76,.97),vec3(.98,.60,.40),senja),vec3(.05,.09,.22),smoothstep(.2,.6,T));",
    "  float siang=1.-smoothstep(.1,.5,T);",
    "  k=mix(k,lang,clamp(s.y*2.4,0.,.30)*W*mix(.5,1.,siang));k*=1.+clamp(s.y,-.2,.06)*W*mix(1.3,1.9,siang);",
    "  vec2 sp=vec2(s.x*2.2-(u-min(surya.x/L.x,airx))*1.15,s.y*3.-.22);",
    "  float ki=exp(-dot(sp,sp)*30.)*(1.-smoothstep(.22,.34,T))*step(surya.y,L.y-L.x*A*(1.-y0)+rad);",
    "  k+=mix(vec3(1.,.98,.90),vec3(1.,.62,.28),senja)*ki*W*(.55+.5*senja)*(.35+.65*smoothstep(0.,.12,y));",
    "  vec2 sb=vec2(s.x*2.2-(u-min(bulan.x/L.x,airx))*1.9,s.y*3.-.20);",
    "  k+=vec3(.62,.74,1.)*exp(-dot(sb,sb)*34.)*W*smoothstep(.62,.9,T)*.42;",
    " }",
    /* matahari */
    " float ds=length(px-surya)/rad,sil=1.-smoothstep(.32,.40,T);",
    " if(zona>.01&&a.g>.02){",
    "  float lap=1.7*dk*(sin(t*.85+u*47.)+.6*sin(t*1.35-u*93.+1.7)),bu=n(vec2(u*260.,t*.55)),bv=n(vec2(u*120.+9.,t*.4));",
    "  float g1=exp(-pow((di-3.4*dk-lap)/(1.15*dk),2.))*smoothstep(.22,.75,bu),g2=exp(-pow((di-9.5*dk+lap*1.3)/(1.5*dk),2.))*smoothstep(.45,.9,bv)*.5;",
    "  k*=1.-.20*zona*exp(-di/(3.2*dk))*(.65+.35*sin(t*.85+u*47.));",
    "  k+=mix(vec3(.80,.82,.80)*.42,vec3(.10,.14,.22)*.8,smoothstep(.15,.5,T))*(g1+g2)*zona;",
    " }",
    " vec3 wm=mix(vec3(1.,.975,.90),vec3(1.,.56,.22),smoothstep(.03,.24,T));",
    " vec3 pd=wm*sil*(exp(-ds*1.25)*.85+exp(-ds*.50)*.30+exp(-ds*.17)*.16)*mix(.25,1.,sky);k=1.-(1.-clamp(k,0.,1.))*(1.-clamp(pd,0.,1.));",
    " k=mix(k,mix(vec3(1.,1.,.97),vec3(1.,.86,.60),smoothstep(.10,.28,T)),(1.-smoothstep(.62,1.02,ds))*sky*sil);",
    /* bulan */
    " float vb=smoothstep(.44,.52,T);",
    " if(vb>0.){vec2 bq=(px-bulan)/(rad*.96);float db=length(bq);vec4 mo=texture2D(pl,bq*.5+.5);",
    "  k+=vec3(.34,.45,.72)*vb*(exp(-db*1.15)*.55+exp(-db*.36)*.20)*mix(.12,1.,sky);",
    "  if(db<1.02)k=mix(k,mo.rgb*mix(vec3(1.15,.86,.62),vec3(1.06),smoothstep(.55,.8,T)),mo.a*sky*vb);}",
    " gl_FragColor=vec4(k,1.);}"
  ].join("\n");

  function muat(src) {
    return new Promise(function (ok, gagal) {
      var i = new Image();
      i.onload = function () { ok(i); };
      i.onerror = gagal;
      i.src = src;
    });
  }

  function hidupkan(sky) {
    var kanvas = sky.querySelector("canvas");
    var gl = kanvas.getContext("webgl", { alpha: false, antialias: false, depth: false, powerPreference: "high-performance" });
    if (!gl || !gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT).precision) return;
    var bikin = function (jenis, kode) { var s = gl.createShader(jenis); gl.shaderSource(s, kode); gl.compileShader(s); return s; };
    var prog = gl.createProgram();
    gl.attachShader(prog, bikin(gl.VERTEX_SHADER, VERT));
    gl.attachShader(prog, bikin(gl.FRAGMENT_SHADER, FRAG));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return;
    gl.useProgram(prog);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    var pos = gl.getAttribLocation(prog, "p");
    gl.enableVertexAttribArray(pos);
    gl.vertexAttribPointer(pos, 2, gl.FLOAT, false, 0, 0);
    var UNIT = ["ps", "pm", "pd", "pa", "pb", "pl", "pt"];
    var U = {};
    UNIT.concat(["L", "surya", "bulan", "pusat", "R", "E", "A", "y0", "t", "T", "geser", "rad", "airx", "lampu"]).forEach(function (k) { U[k] = gl.getUniformLocation(prog, k); });
    UNIT.forEach(function (k, i) { gl.uniform1i(U[k], i); });
    var tekstur = function (k, img, saring) {
      var x = gl.createTexture();
      gl.activeTexture(gl.TEXTURE0 + UNIT.indexOf(k));
      gl.bindTexture(gl.TEXTURE_2D, x);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, saring || gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, saring || gl.LINEAR);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    };
    var dasar = sky.getAttribute("data-dasar");
    var S = { el: sky, siap: false, tampak: false, T: malam() ? 1 : 0, ke: malam() ? 1 : 0, lampu: malam() ? 1 : 0, geser: 0, ada: {}, mutu: 1 };
    var bentuk = function () { return window.matchMedia("(max-aspect-ratio: 5/8)").matches ? "tegak" : "lebar"; };
    var nama = bentuk();
    var lebar = 0, tinggi = 0;
    var ukuran = function () {
      var b = sky.getBoundingClientRect();
      if (!b.width) return;
      lebar = b.width; tinggi = b.height;
      var k = Math.max(0.75, Math.min(window.devicePixelRatio || 1, 2.5, 2880 / lebar) * S.mutu);
      var w = Math.round(lebar * k), h = Math.round(tinggi * k);
      if (kanvas.width !== w || kanvas.height !== h) { kanvas.width = w; kanvas.height = h; gl.viewport(0, 0, w, h); }
    };
    var batas = function (x) { return Math.min(1, Math.max(0, x)); };
    var turun = function (x) { x = batas(x); return Math.pow(x, 1.6); };
    var naik = function (x) { x = batas(x); return 1 - Math.pow(1 - x, 2.2); };
    S.letak = function () {
      var f = BENTUK[nama];
      var r = nama === "tegak" ? Math.max(26, lebar * 0.078) : Math.min(54, Math.max(30, lebar * 0.028));
      var atas = [lebar * 0.80, nama === "tegak" ? 118 : Math.min(190, Math.max(112, tinggi * 0.165))];
      var bawah = [lebar * f.turun[0], tinggi - lebar * f.A * (1 - f.turun[1]) + r * 2];
      var lengkung = nama === "tegak" ? lebar * 0.17 : lebar * 0.012;
      var jalan = function (e) { return [atas[0] + (bawah[0] - atas[0]) * e + lengkung * Math.sin(Math.PI * e), atas[1] + (bawah[1] - atas[1]) * e]; };
      return { r: r, atas: atas, surya: jalan(turun(S.T / 0.36)), bulan: jalan(1 - naik((S.T - 0.42) / 0.40)) };
    };
    S.gambar = function (ms) {
      var f = BENTUK[nama], z = S.letak();
      if (!lebar || !S.ada.pa || (S.T < 0.68 && !S.ada.ps) || (S.T > 0.10 && !S.ada.pm)) return;
      gl.uniform2f(U.L, lebar, tinggi);
      gl.uniform2f(U.surya, z.surya[0], z.surya[1]);
      gl.uniform2f(U.bulan, z.bulan[0], z.bulan[1]);
      gl.uniform2f(U.pusat, z.surya[0], Math.min(z.surya[1], tinggi - lebar * f.A * 0.42));
      gl.uniform1f(U.R, f.R); gl.uniform1f(U.E, f.E); gl.uniform1f(U.A, f.A); gl.uniform1f(U.y0, f.y0); gl.uniform1f(U.airx, f.air);
      gl.uniform1f(U.t, (ms / 1000) % 3600); gl.uniform1f(U.T, S.T); gl.uniform1f(U.geser, S.geser); gl.uniform1f(U.rad, z.r); gl.uniform1f(U.lampu, S.lampu);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    };
    var url = function (x) { return dasar + nama + "-" + x + ".webp" + (V ? "?" + V : ""); };
    var besar = function () { return sky.hasAttribute("data-kecil") || lebar * Math.min(window.devicePixelRatio || 1, 2.5) <= (nama === "tegak" ? 900 : 1700) ? "-kecil" : ""; };
    S.ambil = function (tema) {
      var tugas = [];
      var satu = function (k, u, saring) {
        if (S.ada[k]) return;
        tugas.push(muat(u).then(function (i) { if (!S.ada[k]) { tekstur(k, i, saring); S.ada[k] = true; } }));
      };
      satu("pa", url("peta"));
      satu("pb", url("giliran"));
      satu("pt", url("tepi"));
      if (tema === "siang" || tema === "semua") satu("ps", url("siang" + besar()));
      if (tema === "malam" || tema === "semua") { satu("pm", url("malam" + besar())); satu("pd", url("padam")); satu("pl", dasar + "bulan.webp" + (V ? "?" + V : "")); }
      return Promise.all(tugas);
    };
    var mulai = function () {
      if (S.mulai) return;
      S.mulai = true;
      ukuran();
      S.ambil(malam() ? "malam" : "siang").then(function () {
        S.siap = true;
        S.gambar(performance.now());
        kanvas.classList.add("siap");
        (window.requestIdleCallback || window.setTimeout)(function () { S.ambil("semua").catch(function () {}); });
      }).catch(function () { /* foto biasa tetap tampil */ });
    };
    if (window.ResizeObserver) new ResizeObserver(function () {
      if (bentuk() !== nama) { nama = bentuk(); S.ada = { pl: S.ada.pl }; S.siap = false; kanvas.classList.remove("siap"); S.mulai = false; mulai(); }
      ukuran();
      if (S.siap) S.gambar(performance.now());
    }).observe(sky);
    new IntersectionObserver(function (e) {
      S.tampak = e[e.length - 1].isIntersecting;
      if (S.tampak) mulai();
    }, { rootMargin: "200px" }).observe(sky);
    /* Jika perangkat tidak sanggup, ketajaman kanvas diturunkan supaya gerak tetap mulus. */
    var berat = 0;
    var jaga = function (gerak, dt) {
      berat = dt > (gerak ? 0.034 : 0.047) ? berat + 1 : Math.max(0, berat - 0.5);
      if (berat < 18 || S.mutu < 0.5) return;
      berat = 0;
      S.mutu *= 0.78;
      ukuran();
    };
    var lalu = 0;
    var putar = function (ms) {
      requestAnimationFrame(putar);
      if (!S.siap || !S.tampak || document.hidden) { lalu = ms; return; }
      var gerak = S.T !== S.ke || S.lampu !== S.ke;
      if (!gerak && ms - lalu < 30) return;
      var dt = Math.min(0.05, (ms - lalu) / 1000);
      lalu = ms;
      /* Malam: matahari turun, gelap, bulan naik, baru lampu. Siang: lampu padam dulu, lalu kebalikannya. */
      if (S.ke) {
        S.T = Math.min(1, S.T + dt / 6.4);
        if (S.T > 0.62) S.lampu = Math.min(1, S.lampu + dt / 2.8);
      } else {
        S.lampu = Math.max(0, S.lampu - dt / 1.1);
        S.T = Math.max(0, S.T - dt / 5);
      }
      S.gambar(ms);
      jaga(gerak, dt);
    };
    requestAnimationFrame(putar);
    scenes.push(S);
  }
  if (moving) each(".sky", function (s) { if (s.querySelector("canvas")) hidupkan(s); });
  if (moving && window.matchMedia("(hover: hover)").matches) {
    window.addEventListener("pointermove", function (e) {
      scenes.forEach(function (S) { S.geser += ((e.clientX / window.innerWidth - 0.5) - S.geser) * 0.2; });
    }, { passive: true });
  }

  /* ---------- ganti tema: warna halaman menyebar dari matahari atau bulan ---------- */
  function label(ke) {
    each("[data-ganti]", function (b) { b.setAttribute("aria-label", ke === "malam" ? "Ganti ke mode siang" : "Ganti ke mode malam"); });
    each('meta[name="theme-color"]', function (m) { m.setAttribute("content", ke === "malam" ? "#0a0f1e" : "#fdfcf8"); });
  }
  function pasang(ke) {
    root.setAttribute("data-tema", ke);
    try { localStorage.setItem("tema", ke); } catch (e) { /* tanpa penyimpanan pun tetap jalan */ }
    label(ke);
  }
  function tunggu(ms) { return new Promise(function (ok) { window.setTimeout(ok, ms); }); }

  /* Di halaman yang memperlihatkan langit: tiap bagian berganti warna menurut jaraknya dari matahari atau bulan.
     Layar tidak dibekukan, jadi gerak di langit tetap mulus. */
  function sebarBertahap(ke, x, y) {
    var jauh = Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y));
    var kena = [];
    each("body, body *", function (el) {
      if (el.closest(".sky") || el.closest("svg") && el.tagName !== "svg") return;
      var b = el.getBoundingClientRect();
      if (!b.width || b.bottom < 0 || b.top > window.innerHeight) return;
      var cx = Math.min(Math.max(x, b.left), b.right), cy = Math.min(Math.max(y, b.top), b.bottom);
      var d = el === document.body ? 0 : (Math.hypot(cx - x, cy - y) + Math.hypot(b.left + b.width / 2 - x, b.top + b.height / 2 - y)) / 2;
      kena.push([el, Math.min(1, d / jauh)]);
    });
    kena.forEach(function (k) { k[0].style.setProperty("--tunda", Math.round(k[1] * 750) + "ms"); });
    root.classList.add("ganti-halus");
    void root.offsetWidth;
    pasang(ke);
    return tunggu(1900).then(function () {
      root.classList.remove("ganti-halus");
      kena.forEach(function (k) { k[0].style.removeProperty("--tunda"); });
    });
  }

  /* Di halaman tanpa langit: lingkaran warna melebar dari tombol. */
  function sebarLingkaran(ke, x, y) {
    if (!document.startViewTransition) { pasang(ke); return Promise.resolve(); }
    root.style.setProperty("--gx", x + "px");
    root.style.setProperty("--gy", y + "px");
    root.style.setProperty("--gmax", Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y)) + "px");
    root.classList.add("ganti-tema");
    var beres = function () { root.classList.remove("ganti-tema"); };
    return document.startViewTransition(function () { pasang(ke); }).finished.then(beres, beres);
  }

  function ganti(tombol) {
    var ke = malam() ? "siang" : "malam";
    root.setAttribute("data-tuju", ke);
    var tampak = scenes.filter(function (S) {
      var b = S.el.getBoundingClientRect();
      return S.siap && b.bottom > window.innerHeight * 0.25 && b.top < window.innerHeight * 0.75;
    })[0];
    var siap = tampak ? tampak.ambil("semua").catch(function () {}) : Promise.resolve();
    return siap.then(function () {
      scenes.forEach(function (S) {
        S.ke = ke === "malam" ? 1 : 0;
        if (S === tampak) return;
        S.T = S.lampu = S.ke;
        if (S.mulai) S.ambil("semua").catch(function () {});
      });
      if (!moving) { pasang(ke); return; }
      var kotak = (tampak ? tampak.el : tombol).getBoundingClientRect();
      if (!tampak) return sebarLingkaran(ke, kotak.left + kotak.width / 2, kotak.top + kotak.height / 2);
      return tunggu(ke === "malam" ? 1250 : 2300).then(function () {
        var z = tampak.letak();
        var p = ke === "malam" ? z.surya : z.bulan;
        kotak = tampak.el.getBoundingClientRect();
        return sebarBertahap(ke, kotak.left + p[0], kotak.top + p[1]);
      });
    });
  }
  var sibuk = false;
  each("[data-ganti]", function (b) {
    b.addEventListener("click", function () {
      if (sibuk) return;
      sibuk = true;
      var selesai = function () { sibuk = false; };
      ganti(b).then(selesai, selesai);
    });
  });
  root.setAttribute("data-tuju", malam() ? "malam" : "siang");
  label(malam() ? "malam" : "siang");
  if (window.location.hostname === "127.0.0.1") window.__langit = scenes; /* hanya untuk uji di laptop */
})();
