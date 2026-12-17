'use strict';
// Survey::KeepHall is the origin. Use (east, north) in metres so that plan
// coordinates are (+local Y,+local X). Only the SVG group flips north up.
const levels = {
  hall:  ['The entrance floor','Gate level','LowerHall'],
  upper: ['The upper chambers','9 m above gate','Court'],
  lower: ['The undercroft','9 m below gate','Gaol']
};
const modes = {built:'As built',secrets:'Proposed secret routes',former:'Former layout'};
const links = {
  A:['lower','West flight','the gate','the service crossing'],
  B:['upper','East flight','the gate','the upper gallery'],
  C:['upper','West spiral','the buttery','the counting room'],
  D:['upper','East spiral','council','the lord’s solar']
};
const options = [
  ['Buttery hideaway','A false cupboard back opens into a new five-metre room. Build it in the gap between the stair wall and the hearth passage.','Buttery'],
  ['The steward’s stair','A private spiral could join the accounts desk to the tithe stores below. Move the sideboard and the stack of bales, then build the shaft.','Steward'],
  ['The chained register','Hinge two shelves back to back. A single opening through their shared partition would link the archive and charter closet.','Archive'],
  ['The missing prisoner','Turn the registry shelves into a door. A short dogleg under the west spiral could reach the open north-west cell behind the ward gate.','Registry']
];
const former = {
  hall:['The gate and the feast','The original entrance opened straight onto the banquet. The kitchen range and council were reached through two arches by the great hearth.','LowerHall'],
  upper:['The private floor','The original public stair entered halfway along the east side of the throne room. The arches near the dais led to the two private wings.','Court'],
  lower:['The service crossing','The west stair ends between the ward gates. Cross to the east for wine and sealed stores. For the cliff, turn north, take the west passage to the registry, then turn south to the counter and west again. The platform is on this level.','CrossWard']
};
const reading = {
  hall:['A hall for audiences','Twelve metres into the hall, the ceiling opens to the high windows. Follow the crimson runner towards the throne. The arches beside the dais lead west to the kitchens and east to council. Turn left behind the carved screen at the gate for the prison stair.','Feast'],
  upper:['A gallery above the court','From the east stair turn south for the banquet above the gate. Turn north to reach the solar and the bridge to the counting room. The galleries enclose a 12 × 33 m opening over the audience hall.','Court'],
  lower:former.lower
};
const el=id=>document.getElementById(id);
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
let level='hall',mode='built',night=false;
const address=(l,m=mode)=>'#'+l+'-'+m+(night?'-night':'');
const tour=id=>'Keep.html#'+id+(night?'-night':'');
const other=(l,k)=>l==='hall'?links[k][0]:'hall';
const stairs=l=>Object.keys(links).filter(k=>l==='hall'||links[k][0]===l);
const ideas=l=>({hall:[1,2],upper:[3],lower:[2,4]})[l];

// Separate drawing passes keep furnishings beneath walls and type.
function plan(l,m){
  const upper=l==='upper', low=l==='lower', hall=l==='hall', grand=m!=='former'&&!low, secret=m==='secrets';
  const L=low?-54:-48, R=L+96;
  const ink='#283235', paper='#f6f0df', faint='#92856c', teal='#175b60', red='#9d351f';
  const stone='#ece3cb', wing='#ebddc2', family='#ead6bb', blue='#cbded8';
  const id=l+'-'+m;
  const pat=key=>'url(#'+id+'-'+key+')';
  let floors='',marks='',walls='',labels='',overlay='',key='';
  const box=(x,y,w,h,c,more='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" ${more}/>`;
  const path=(d,c=ink,w=.48,more='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" ${more}/>`;
  const line=(x,y,u,v,c,w,more)=>path(`M${x} ${y}L${u} ${v}`,c,w,more);
  const dot=(x,y,r,c,s='none',w=.12)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="${s}" stroke-width="${w}"/>`;
  function text(x,y,s,size=1.4,c=ink,style='',angle=0,anchor='middle'){
    const lines=s.split('|'),dy=1.04*size;
    return `<g transform="translate(${x} ${y}) scale(1 -1) rotate(${angle})"><text font-size="${size}" text-anchor="${anchor}" fill="${c}" ${style}>`+
      lines.map((v,i)=>`<tspan x="0" y="${(i-(lines.length-1)/2)*dy+size*.33}">${esc(v)}</tspan>`).join('')+'</text></g>';
  }
  const sans='font-family="Segoe UI,Arial,sans-serif" font-weight="600"';
  const caps=sans+' letter-spacing=".16"';
  const halo='paint-order="stroke" stroke="'+paper+'" stroke-opacity=".88" stroke-width=".38" stroke-linejoin="round"';
  const label=(x,y,s,view,size=1.57,angle=0,style='')=>{
    const name=text(x,y,s,size,ink,halo+' '+style,angle);
    labels+=view?`<a href="${tour(view)}"><title>${esc(s.replaceAll('|',' '))} · Open current view</title>${name}</a>`:name;
  };
  function area(x1,x2,n1,n2,c=stone){
    const rect=fill=>box(Math.min(x1,x2),n1,Math.abs(x1-x2),n2-n1,fill);
    floors+=rect(c)+rect(pat('flags'));
  }
  // Gaps are walkable. Thin paired threshold strokes show their width.
  function wall(vertical,a,b,n,gaps=[],w=.58){
    if(b>n) return wall(vertical,a,n,b,[...gaps].reverse(),w);
    let start=b;
    const part=(u,v,c,t)=>vertical?line(a,u,a,v,c,t):line(u,a,v,a,c,t);
    for(const [mid,r] of gaps){
      walls+=part(start,mid-r,ink,w);
      marks+=part(mid-r,mid+r,'#b0956d',.1);
      for(const end of [mid-r,mid+r])walls+=part(end-.1,end+.1,ink,w+.33);
      start=mid+r;
    }
    walls+=part(start,n,ink,w);
  }
  const H=(y,x,X,doors,w)=>wall(false,y,x,X,doors,w);
  const V=(x,y,Y,doors,w)=>wall(true,x,y,Y,doors,w);
  function pier(x,y,w=1.5){
    walls+=box(x-w/2,y-w/2,w,w,ink)+dot(x,y,w*.3,'#52584f','#d0bd95',.063);
  }
  function board(x,y,w,d){
    marks+=box(x-w/2,y-d/2,w,d,'#c7aa80','stroke="#8d7351" stroke-width=".1" rx=".09"');
    marks+=box(x-w*.42,y-d*.43,w*.84,d*.86,'none','stroke="#f0d6a4" stroke-width=".08"');
  }
  function badge(x,y,k){
    const target=other(l,k);
    overlay+=`<a class="step" aria-label="Stair ${k} to ${levels[target][0]}" href="${address(target,m)}"><title>${links[k][1]} · ${levels[target][0]}</title>${dot(x,y,1.35,teal,paper,.17)}${text(x,y,k,1.6,paper,sans)}</a>`;
  }
  function idea(x,y,k){
    overlay+=dot(x,y,1.22,red,paper,.17)+text(x,y,String(k),1.45,paper,sans);
  }
  const broken='stroke-dasharray=".55 .32" stroke-linejoin="round"';
  function hidden(x,y,w,d){
    overlay+=box(x,y,w,d,'#f8d6b9',`stroke="${red}" stroke-width=".22" ${broken}`);
  }
  function hiddenPath(d){
    overlay+=path(d,paper,.65)+path(d,red,.3,broken);
  }
  function bench(x,y,w,d){
    board(x,y,w,d);
    for(const s of [-1,1]){
      if(w>d)board(x,y+s*(d/2+.45),w-.2,.4);
      else board(x+s*(w/2+.45),y,.4,d-.2);
    }
  }
  function winding(s){
    // Turnpike::Centre and the doorway out of the transverse link.
    const e=15.6*s;
    area(12*s,19.2*s,36.77,41.23,stone);
    H(36.77,12*s,19.2*s);
    H(41.23,12*s,19.2*s,[[e,.94]]);
    area(e-.96,e+.96,41.23,42.85,blue);
    for(const k of [-1,1])V(e+k*1.04,41.23,42.42,[],.34);
    floors+=dot(e,44.6,2.72,blue);
    for(let i=0;i<=30;i++){
      const a=i*Math.PI/15;
      marks+=line(e,44.6,e+2.6*Math.cos(a),44.6+2.6*Math.sin(a),teal,.072);
    }
    walls+=path(`M${e-.94} 42.095a2.68 2.68 0 1 0 1.88 0`,ink,.44)+dot(e,44.6,.56,ink);
    badge(e,44.6,s<0?'C':'D');
  }
  function flight(s){
    const e=s*15,k=s<0?'A':'B';
    area(12*s,18*s,0,30,blue);
    V(18*s,0,30,[],.85);
    for(const n of [0,30])H(n,12*s,18*s,[],.64);
    for(let i=0;i<=36;i++)marks+=line(e-2.5,6+i*.5,e+2.5,6+i*.5,'#4e8884',.087);
    const high=hall?22.7:7.3, sign=hall?1:-1;
    marks+=line(e-1.46,7.3,e-1.46,22.7,teal,.2)+path(`M${e-2.05} ${high-sign*1.4}l.59 ${sign*1.4} .59 ${-sign*1.4}`,teal,.25);
    const direction=hall?(s<0?'DOWN TO GAOL':grand?'UP TO GALLERY':'UP TO COURT'):(s<0?'UP TO HALL':'DOWN TO HALL');
    labels+=text(e+.65,15,direction,1.14,teal,halo+' '+sans,-90);
    badge(e,hall?3:27,k);
  }
  function towers(s){
    for(const back of [true,false]){
      const n=back?44.4:.079;
      const d=`M${31*s} ${n-3.79} h${4.2*s}l${2.54*s} 1.93v3.72l${-2.54*s} 1.93h${-4.2*s}`;
      floors+=`<path d="${d}Z" fill="#d9c9a8"/>`;
      walls+=path(d,ink,.63,'stroke-linejoin="round"');
      if(!back)V(31*s,n-3.79,1,[],.52);
      if(back)V(31*s,47.2,n+3.79,[],.52);
      const names=upper?(s<0?[['Loom','Loom'],['Physic','Physic']]:[['Star|tower','Orrery'],['Crown','CrownJewels']]):
        (s<0?[['Porter','Porter'],['Watch|mess','Vigil']]:[['Bell','Belfry'],['Mews','Mews']]);
      label(34.4*s,n,...names[+back],1.44);
    }
  }
  function range(s){
    const east=s>0;
    area(19.2*s,31*s,1,47.2,east?family:wing);
    area(31*s,37*s,4,39,east?family:wing);
    V(s*19.2,1,47.2,[[39,1.8]]);
    V(s*37,4,39,[],.7);
    for(const y of [1,47.2])H(y,19.2*s,31*s);
    for(const y of [4,39])H(y,31*s,37*s);
    V(31*s,1,4,[[2.8,1.04]]);
    V(31*s,39,47.2,[[44.4,1.04]]);
    towers(s);
    if(upper){
      for(const n of [11,22,33]){
        H(n,19.2*s,31*s,[[23*s,1.3]]);
        H(n,31*s,37*s,east&&n===22?[[34,1.079]]:[]);
      }
      V(s*31,4,39,[[7.5,1.13],[16.5,1.56],[27.5,1.38],[36,1.09]]);
      const rooms=east?[
        ['Guest|supper','Visitor','Guest|bed','Visitor'],['Inner|chamber','InnerRoom','State|bed','StateBed'],
        ['Private|council','Petitions','Oratory','Oratory'],['Lord’s solar','Solar','Robing','Robing']
      ]:[
        ['West guest','BlueRoom','Writing','WritingRoom'],['Heir’s room','Heir','Bath','Bath'],
        ['Library','Library','Archive','Archive'],['Counting|room','Counting','Charters','Rolls']
      ];
      for(const [i,n] of [7.5,16.5,27.5,36].entries()){
        const [title,v,annex,v2]=rooms[i];
        label(s*25,[6.1,16.5,27.5,40][i],title,v,1.62);
        label(s*34,n,annex,v2,1.35,annex.length>6?-90:0);
      }
      if(east){
        for(const n of [7.36,16.95])board(35.17,n,2.1,2.7);
        board(35.6,27.5,1.32,5.2);
      }else{
        for(const n of [23,32,34,38])board(-34,n,4.6,.77);
        for(const n of [9.04,13.02])board(-27,n,2.5,2.4);
      }
      board(s*25,46.2,3.4,1.4);
      if(secret&&!east){
        hiddenPath('M-33.2 30.9V35');
        idea(-29.58,33,3);
        hiddenPath('M-30.8 33H-33.2');
      }
    }else{
      for(const n of [14.4,31.4])H(n,19.2*s,37*s,[[24.3*s,1.4],[32.5*s,1.3]],.74);
      for(const n of [8.8,17.6,28.2,36])pier(s*27.72,n,.91);
      if(!east){
        board(-35.38,22.9,2.4,7.56);
        board(-28.72,22.9,1.54,5.96);
        board(-35.3,9.1,2.32,4.27);
        board(-30.36,9.32,1.18,5.1);
        board(-20.74,8.25,1.87,7.1);
        board(-20.32,35,.96,3.8);
        board(-27.14,41.32,1.21,4.36);
        label(-28.3,36.55,'Buttery','Buttery',1.85);
        label(-28.25,22.9,'Great kitchen','Kitchen',1.91);
        label(-31.86,7.26,'Bakehouse','Bakehouse',1.45);
        label(-24.05,7.26,'Brewing','Brewery',1.42);
      }else{
        board(28.71,22.9,2.16,6.86);
        board(35.29,22.9,2.44,6.61);
        board(28.32,34.79,1.37,3.68);
        board(20.52,34.92,.97,3.64);
        board(30.35,8.98,2.17,5.68);
        label(28,36.55,'Steward’s|accounts','Steward',1.78);
        label(28,22.9,'Council room','Council',1.91);
        label(28,8.2,'Constable','Constable',1.84);
      }
    }
    winding(s);
  }

  function dais(y){
    for(let i=0;i<5;i++)marks+=box(-5+.42*i,y-5+i*.42,10-.84*i,10-i*.42,i%2?'#d7b575':'#e1c489','stroke="#96774c" stroke-width=".085"');
    board(0,y+.24,3.64,2.01);
    label(0,y,'Throne',grand?'Embers':null,1.62);
  }
  function reception(){
    // Central shell from BlackKeep::FStorey::Shell, Feast and Audience.
    area(-12,12,0,48,upper?'#eddbb7':'#eee1c2');
    H(48,-12,12,[],1.06);
    H(0,-12,12,hall?[[0,2.16]]:[],1.06);
    for(const s of [-1,1]){
      const e=s*12;
      V(e,0,48,hall?[[3,1.8],[39,1.8]]:s>0?[[27,1.8],[39,1.8]]:[[39,1.8]],.74);
      range(s);
      if(hall||s>0)flight(s);
      for(let n=6;n<48;n+=6)pier((upper?7.85:6)*s,n,upper?1.77:1.45);
    }
    if(hall){
      area(-2.22,2.22,-10.6,0);
      for(const s of [-1,1]){
        V(2.48*s,-10.6,0,[],.7);
        for(let n=-10;n<0;n+=2.95)marks+=line(-2.08,n,2.08,n,faint,.1);
      }
      marks+=path('M0 -10.85V-2m-1 -2L0 -2 1 -4',teal,.33);
      label(9.15,-7.93,'Main gate','SouthGallery',1.85);
      marks+=path('M3.4 -7.93H4.68',ink,.14);
    }
    if(hall&&!grand){
      for(const s of [-1,1])for(const n of [11,17,27,33])bench(3.87*s,n,1.3,5.72);
      board(0,46.3,8,3.46);
      label(0,46.06,'Hearth',null,1.62);
      label(0,22,'Great hall','LowerHall',2.26);
      label(0,6.34,'Feast tables',null,1.4);
    }else if(!upper||!grand){
      const y=upper?42:40;
      marks+=box(-1.96,1.4,3.92,y-6.28,'#d7a496');
      for(const s of [-1,1])marks+=line(s*1.65,1.4,s*1.65,y-5,'#f4d092',.13);
      dais(y);
      label(0,23,hall?'Grand|audience hall':'Presence|chamber',hall?'Feast':null,2.12);
      if(hall){
        marks+=box(-6,12,12,33,'none','stroke="'+red+'" stroke-width=".16" '+broken);
        labels+=text(0,10.32,'HIGH VAULT BEGINS',1,red,caps+' '+halo);
        marks+=path('M-9 4.85V.7',red,.44);
        label(-9.54,9.27,'Screen','PorterScreen',1.27);
      }
    }else{
      marks+=box(-6,12,12,33,paper)+box(-6,12,12,33,pat('void'),'stroke="'+red+'" stroke-width=".23"');
      marks+=path('M-6 12L6 45M6 12L-6 45','#af8567',.12);
      label(0,28,'Open to|hall below',null,1.76);
      label(-9.8,30,'Gallery','Gallery',1.5,-90);
      label(9.8,30,'Gallery','UpperTurn',1.5,-90);
      for(const n of [3.18,9.08])bench(0,n,11.55,1.24);
      label(0,6.03,'Banquet room','Banquet',1.76);
      label(0,46.3,'Bridge','Minstrel',1.3);
    }
    if(secret&&hall){
      hidden(-18.3,31.4,5,5);
      hiddenPath('M-21.5 35H-15.8V33.9');
      idea(-15.8,33.9,1);
    }
  }
  function cellar(s){
    const east=s>0;
    area(19.56*s,36.64*s,1.36,46.64,east?'#e7d4b3':'#ded7bf');
    H(1.36,19.56*s,36.64*s);
    H(46.64,19.56*s,36.64*s);
    V(19.56*s,1.36,46.64,[[east?27:33,1.8]]);
    V(36.64*s,1.36,46.64,east?[]:[[21,1.8]]);
    const door=east?27:33;
    area(12*s,19.55*s,door-2.23,door+2.23);
    for(const i of [-1,1])H(door+i*2.23,12*s,19.55*s,[],.49);
    for(const y of [25.6,31.2])for(let n=6;n<=42;n+=6)pier(s*y,n,1.46);
    if(east){
      H(24,19.56,36.64,[[28.4,1.9]],.78);
      H(30,19.56,36.64,[[22.58,2.05]],.78);
      for(const n of [9,15,21,33,39])for(const e of [20.88,35.35]){
        if(n>24)board(e,n,1.4,3.3);
        else for(const i of [-1,0,1])marks+=dot(e,n+i*1.13,.53,'#cbbb99','#897955');
      }
      label(28.42,38.6,'Tithe stores','Supplies',1.81);
      label(29.22,33,'Weighing desk','Balance',1.4);
      label(28.44,27,'Stores lobby','TitheGate',1.53);
      label(28.3,14.95,'Wine vault','WineVault',1.84);
      label(28.3,9.04,'Vintner','Vintner',1.42);
    }else{
      for(const n of [18,24])H(n,-36.64,-19.56,[[-22.58,2.05]],.78);
      V(-31.2,1.36,18,[[15,2.04]],.76);
      V(-25.6,24,46.64,[[33,2.04]],.76);
      for(const n of [9,15,27,33,39])board(-35.96,n,.82,4.05);
      for(const n of [9,15,27,39])board(-20.21,n,.85,4.03);
      label(-31.24,38.94,'Property|records','Registry',1.72);
      label(-22.59,36.3,'Registry','LastWalk',1.49,-90);
      label(-26,11.8,'Forfeiture|office','Forfeitures',1.58);
      label(-34,9.18,'Files','Writ',1.46,-90);
      label(-30.45,21,'Postern passage','Procession',1.37);
      // The small connecting vault leads to the rotated exterior stage.
      area(-38.6,-36.6,19.16,22.84);
      area(-51,-38.6,14.8,27.2,'#d6bd98');
      V(-38.6,14.8,27.2,[[21,1.8]]);
      for(const i of [-1,1]){
        H(21+2.04*i,-38.6,-36.64);
        H(21+6.2*i,-51,-38.6);
      }
      for(let i=1;i<15;i++)marks+=line(-50.9,14.8+.83*i,-38.7,14.8+.83*i,faint,.08);
      marks+=line(-51,14.8,-51,27.2,ink,.28,broken);
      board(-45.72,21,5.1,4.92);
      label(-44.8,21,'Execution|platform','Cliffside',1.62);
      label(-44.83,12.47,'West cliff','WestSpur',1.46);
      if(secret){
        overlay+=path('M-21.5 39H-16V37.68H-10', '#f5d7b9',1.45);
        hiddenPath('M-21.5 39H-16V37.68H-10');
        idea(-16,39,4);
      }
    }
  }
  function gaol(){
    area(-12,12,0,48,'#e1ddcb');
    H(48,-12,12,[],1);
    H(0,-12,12,[],1);
    for(const s of [-1,1]){
      V(12*s,0,48,s<0?[[27,1.8],[33,1.8]]:[[27,1.8]],.74);
      for(let n=0;n<=48;n+=6){
        H(n,5.5*s,12*s,[],.49);
        pier(5.5*s,n,1.52);
        if(n===48||n===24||(n===30&&s<0))continue;
        const open=s<0?n===6||n===36:n===12||n===30;
        if(!open)floors+=box(s<0?-12:5.5,n,6.5,6,pat('closed'));
        V(5.5*s,n,n+6,open?[[n+3,1]]:[],.66);
        if(open){
          walls+=line(5.5*s,n+3+.95*s,7.36*s,n+3+.95*s,ink,.18);
          label(8.85*s,n+3,'Cell',s>0&&n===12?'Prisoner':null,1.4);
        }
      }
      cellar(s);
    }
    for(const n of [24,36]){
      H(n,-5.5,5.5,[[0,1.54]],.75);
      for(const s of [-1,1])walls+=line(s*1.56,n,s*1.56,n+(n===24?-2:2),ink,.23);
    }
    flight(-1);
    label(0,42,'North|ward','CrossWard',1.66);
    label(0,30.75,'Service|crossing','CrossWard',1.63);
    label(0,14,'South|ward','Gaol',1.74);
    label(0,4,'Watch',null,1.48);
    label(-15.54,33,'West',null,1.34);
    label(15.63,27,'East',null,1.34);
    labels+=text(-44.78,30.5,'RAVINE',1.06,faint,caps);
    for(let i=0;i<6;i++){
      const x=-52.23-.21*i;
      marks+=path(`M${x} 32q-.9 -4 .13 -7t-.12 -7t.32 -7`,faint,.078);
    }
  }
  if(low)gaol();else reception();
  if(secret&&!upper){
    overlay+=dot(15.6,33.9,2.55,'#f8d6b9',red,.22);
    hiddenPath('M15.6 33.9L15.6 34.9H21.3');
    idea(15.6,33.9,2);
  }

  // Dotted line is a reading guide. Only a lettered stair changes floor.
  const guide=low?
    'M-15 27H22.58V33M22.58 27H28.4V20M-3 27V33H-22.58V21H-40.8M-22.58 21V14M0 27V38M0 27V20':
    hall?(grand?'M-15 3H-10.55V6.9H-7.6V3H15M0 -2V33H-9.8V39H-24.3V6M0 33H9.8V39H24.3V6':
                 'M-15 3H15M0 -2V39M-24.3 6V39H24.3V6')+'M-15.6 39V44.5M15.6 39V44.5':
    'M-23 6V39H-9.83'+(grand?'V46.52H9.83V39M-9.83 39V6H9.83V39':'V32.7H9.83V39')+'H23V6M-15.6 39V44.5M15.6 39V44.5'+(grand?'M15 27H9.83':'M15 27H9.83V32.7');
  marks+=path(guide,teal,.25,'stroke-dasharray=".14 .56" stroke-linecap="round" stroke-linejoin="round"');
  const heading=m==='built'?'CURRENT PLAN':m==='secrets'?'PROPOSAL   /   SECRET ROUTES':low?'FORMER PLAN   /   UNCHANGED':'FORMER PLAN';
  key+=text(L+3,53.35,levels[l][0],2.65,ink,'',0,'start')+
    text(L+3,50.74,levels[l][1].toUpperCase(),1.04,teal,caps,0,'start')+
    text(R-8.5,52.28,heading,1.12,m==='built'?teal:red,caps,0,'end');
  key+=text(R-4.6,54.28,'N',1.45,ink,sans)+
    `<path transform="translate(${R-4.6} 50.89)" d="M0 2.22L1.26 -1.35 0 -.65 -1.26 -1.35Z" fill="${ink}"/>`;
  key+=line(L+3,-12.22,R-3,-12.22,faint,.072);
  const kt=(e,word)=>text(e,-14.98,word,1.12,ink,sans,0,'start');
  key+=line(L+3,-15,L+6,-15,ink,.67)+kt(L+6.92,'Wall')+
    line(L+12.3,-15,L+15.62,-15,teal,.29,'stroke-dasharray=".16 .55" stroke-linecap="round"')+kt(L+16.5,'Main route')+
    dot(L+28,-15,.98,teal)+text(L+28,-15,low?'A':'B',1.23,paper,sans)+kt(L+29.7,'Stair');
  if(low)key+=box(L+36,-15.76,2.1,1.55,pat('closed'))+kt(L+39,'Closed cell');
  if(secret){
    const u=L+(low?51:38);
    key+=line(u,-15,u+3,-15,red,.3,broken)+kt(u+4,'Proposed connection');
  }else if(!low)key+=boardKey();
  function boardKey(){
    return box(L+38,-15.59,2.73,1.19,'#c7aa80')+kt(L+41.62,'Furnishings');
  }
  for(let n=0;n<4;n++)key+=box(R-14+2.5*n,-15.34,2.5,.68,n%2===0?ink:paper,`stroke="${ink}" stroke-width=".1"`);
  key+=kt(R-15.6,'0')+kt(R-3.57,'10 m');
  const linksKey=low?['A   ↑  Gate']:
    upper?['B   ↓  Gate','C   ↓  Buttery','D   ↓  Council']:
    ['A   ↓  Undercroft',grand?'B   ↑  Gallery':'B   ↑  Court','C   ↑  Counting room','D   ↑  Solar'];
  const captions=secret?(low?['2   ↑  To the steward','4   Registry to north cell']:upper?['3   Pivoting bookcase between archive and charters']:
    ['1   Room behind the buttery','2   ↓  To the tithe stores']):linksKey;
  const at=hall?[-42,-25,14.5,33]:low?[-43,-21]:[-36,-12,14];
  captions.forEach((caption,i)=>{
    const x=secret?(upper?-23:i===0?(low?-38:-39):low?-5:17):at[i];
    key+=text(x,-8.07,caption,1.32,secret?red:teal,sans,0,'start');
  });
  // SVG is also exported independently. All styling is local to the drawing.
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${L} -56 96 73" width="1920" height="1460" role="group" aria-label="${levels[l][0]} · ${modes[m]}" font-family="Georgia,serif">
    <defs>
      <pattern id="${id}-flags" width="2" height="2" patternUnits="userSpaceOnUse"><path d="M0 2V0H2" stroke="#87765c" stroke-opacity=".24" fill="none" stroke-width=".07"/></pattern>
      <pattern id="${id}-closed" width=".69" height=".69" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width=".69" height=".69" fill="#c5c6ba"/><path d="M.35 0V.69" stroke="#626c66" stroke-width=".09"/></pattern>
      <pattern id="${id}-void" width=".77" height=".77" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M.35 0V.77" stroke="#b68562" stroke-width=".07"/></pattern>
    </defs>
    <g transform="scale(1 -1)">
      ${box(L,-17,96,73,paper)}${floors}${marks}${walls}${labels}${overlay}${key}
    </g>
  </svg>`;
}

function show(){
  const [l,m,light]=location.hash.slice(1).split('-');
  level=Object.hasOwn(levels,l)?l:'hall';
  mode=Object.hasOwn(modes,m)?m:'built';
  night=light==='night';
  document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===mode));
  document.querySelectorAll('[data-level]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.level===level));
  el('sheet').innerHTML=plan(level,mode);
  el('sheet').scrollLeft=(el('sheet').scrollWidth-el('sheet').clientWidth)/2;
  const [title,desc,scene]=(mode==='former'?former:reading)[level];
  el('tour').href=tour(levels[level][2]);
  const picture=`<a href="${tour(scene)}" id="photo"><img src="keep/${night?'Night':'Day'}/${scene}.jpg" alt="${esc(reading[level][0])}"><span>Current in-game view ↗</span></a>`;
  const notes=ideas(level).map(i=>{
    const [name,info,place]=options[i-1];
    const more=i===2?` <a href="${address(level==='lower'?'hall':'lower')}">Other end →</a>`:'';
    return `<div class="idea"><i>${i}</i><span><b>${name}</b>${info} <a href="${tour(place)}">View site ↗</a>${more}</span></div>`;
  }).join('');
  el('detail').innerHTML=mode==='secrets'?
    `<div class="overline">Unbuilt &nbsp; / &nbsp; ${levels[level][1]}</div><h2>Possible secrets</h2>${notes}`:
    `${picture}<div class="overline">${modes[mode]} &nbsp; / &nbsp; ${levels[level][1]}</div><h2>${title}</h2><p>${desc}</p>`;
  const steps=stairs(level).map(k=>{
    const [to,name,from,start]=links[k];
    const dest=mode==='former'&&k==='B'?'the presence chamber':start;
    const direction=level==='hall'?(to==='upper'?'Up':'Down'):(level==='lower'?'Up':'Down');
    return `<a href="${address(other(level,k))}"><i>${k}</i><span><b>${name}</b>${direction} to ${level==='hall'?dest:from}</span><em>→</em></a>`;
  });
  el('connections').innerHTML=steps.join('');
  if(mode==='built'&&level!=='lower')el('connections').innerHTML+=
    `<p><a href="${address(level==='hall'?'upper':'hall')}" style="color:var(--gold)">${level==='hall'?'See the new gallery above':'See the throne below'} →</a></p>`;
  el('hint').textContent='Select a stair letter to change floors. Room names open the current tour.';
}
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{location.hash=address(level,b.dataset.mode)});
document.querySelectorAll('[data-level]').forEach(b=>b.onclick=()=>{location.hash=address(b.dataset.level)});
window.addEventListener('hashchange',show);
window.addEventListener('beforeprint',()=>{el('paper').innerHTML=Object.keys(levels).map(l=>plan(l,mode)).join('')});
window.addEventListener('afterprint',()=>el('paper').replaceChildren());
el('print').onclick=()=>window.print();
el('save').onclick=()=>{
  const svg=el('sheet').firstElementChild;
  const source=new Blob([new XMLSerializer().serializeToString(svg)],{type:'image/svg+xml;charset=utf-8'});
  const url=URL.createObjectURL(source),image=new Image(),name=`Keep-${level}-${mode}.png`;
  image.onload=()=>{
    const c=document.createElement('canvas');
    c.width=2880;c.height=2190;
    c.getContext('2d').drawImage(image,0,0,c.width,c.height);
    URL.revokeObjectURL(url);
    c.toBlob(blob=>{
      const a=document.createElement('a');
      a.href=URL.createObjectURL(blob);a.download=name;a.click();
      setTimeout(()=>URL.revokeObjectURL(a.href),30000);
    });
  };
  image.src=url;
};
show();

