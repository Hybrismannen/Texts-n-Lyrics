/* Texts-n-Lyrics: source-linked, interactive literary atlas. No third-party JS. */
(function(){
"use strict";
var ROOT=document.body.dataset.root||"";
var PAGE=document.body.dataset.page||"home";
var ARTIST=document.body.dataset.artist||"";
var GH="https://github.com/Hybrismannen/Texts-n-Lyrics/blob/";
var state={atlas:null,qa:null,links:null,homes:null,selected:null,filter:"",kind:"",label:"",limit:30};
var names={home:"Helhetsdashboard",works:"Textarkiv",homes:"Verkshem och källstatus",artists:"Artistprofiler",genres:"Genrer och former",themes:"Teman och motiv",words:"Ord och semantik",figures:"Figurer och referenser",quality:"Källor och kvalitetskontroll",publications:"Publiceringsbibliotek",wp02:"Författarskapsanalys"};
var nav=[["home","Helhet"],["works","Källtexter"],["homes","Alla verkshem"],["artists","Artister"],["genres","Genrer"],["themes","Teman"],["words","Språk"],["figures","Figurer"],["quality","Källkontroll"],["publications","Publiceringsbibliotek"],["wp02","WP02-analys"]];
var nf=new Intl.NumberFormat("sv-SE");
var stop=new Set(("the and that this these those with from into than for are was were have has had could would should " +
"you your they their them about such this just very some when where what why how all any not can don wont " +
"its our out over under here there then just been more much i me my we us it is a an be to of on in at " +
"en ett och att som det den där du jag vi ni han hon sin sina den inte för med av på eller om är har var " +
"de dem dessa deras våra din kan ska skulle till från när vad vem hur vem ut men man sig sitt mig dig " +
"di mi yuh dem fi seh inna pon nuh wid dat deh caw wah waah").split(/\s+/));
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}
function fmt(n){return nf.format(Number(n)||0)}
function url(path){return GH+String(path).split("/").map(encodeURIComponent).join("/")}
function a(u,s){return '<a href="'+esc(u)+'" target="_blank" rel="noopener">'+esc(s)+'</a>'}
function go(k){return ROOT+(k==="home"?"index.html":k+".html")}
function box(title,inner,note){return '<section class="block"><h2>'+esc(title)+'</h2>'+(note?'<p class="block-note">'+esc(note)+'</p>':"")+inner+'</section>'}
function num(label,value){return '<div class="metric"><strong>'+esc(fmt(value))+'</strong><small>'+esc(label)+'</small></div>'}
function stats(data){return '<div class="metrics">'+data.map(function(x){return num(x[0],x[1])}).join("")+'</div>'}
function rows(head,body){return '<div class="table-wrap" tabindex="0" role="region" aria-label="Rullningsbar datatabell"><table class="data-table"><thead><tr>'+head.map(function(x){return '<th scope="col">'+esc(x)+'</th>'}).join("")+'</tr></thead><tbody>'+body.map(function(row){return "<tr>"+row.map(function(val){return "<td>"+val+"</td>"}).join("")+"</tr>"}).join("")+'</tbody></table></div>'}
function tally(items){var m=new Map();items.forEach(function(k){m.set(k,(m.get(k)||0)+1)});return [...m].sort(function(a,b){return b[1]-a[1]})}
function fromObj(o){return Object.entries(o||{}).sort(function(a,b){return b[1]-a[1]})}
function chart(data,style,maxItems){data=data.slice(0,maxItems||12);if(!data.length)return '<p class="empty">Inget underlag i detta urval.</p>';var m=Math.max(1,...data.map(function(d){return d[1]}));return '<div class="bars">'+data.map(function(d){return '<div class="bar-item"><div class="bar-label">'+esc(d[0])+'</div><div class="bar-track"><div class="bar-fill '+(style||"")+'" style="width:'+(d[1]/m*100).toFixed(2)+'%"></div></div><div class="bar-val">'+fmt(d[1])+'</div></div>'}).join("")+"</div>"}
function tok(str){return (String(str||"").toLocaleLowerCase("sv-SE").match(/[\p{L}\p{M}]+(?:['’\-][\p{L}\p{M}]+)*/gu)||[])}
function wordFreq(ds){var o=new Map();ds.forEach(function(d){tok(d.full_text).forEach(function(w){o.set(w,(o.get(w)||0)+1)})});return [...o].sort(function(a,b){return b[1]-a[1]})}
function contentFreq(ds,limit){return wordFreq(ds).filter(function(x){return x[0].length>2&&!stop.has(x[0])}).slice(0,limit||25)}
function groupThemes(ds){return tally(ds.flatMap(function(d){return Object.keys(d.auto_themes||{})}))}
function groupSubjects(ds){return tally(ds.flatMap(function(d){return Object.keys(d.auto_subjects||{})}))}
function groupGenres(ds){return tally(ds.map(function(d){return d.genre}))}
function sourcePage(d){var path=state.links?.source_pages?.[d.original];return path?url(path):url(d.original)}
function docRow(d){return [a(sourcePage(d),d.title),esc(d.genre),fmt(d.tokens),a(url(d.readable||d.original),"Läs källtext")]}
function mark(s){return '<span class="tag">'+esc(s)+'</span>'}
function tagList(items){return '<div class="tags">'+(items||[]).map(mark).join("")+'</div>'}
function pane(id,s){document.getElementById(id).innerHTML=s}
function title(head,desc){return '<div class="hero"><div class="kicker">Texts-n-Lyrics / Litterär atlas</div><h1>'+head+'</h1><p>'+esc(desc)+'</p></div>'}
function menu(){
document.getElementById("app").innerHTML='<div class="site"><aside class="side"><a href="'+go("home")+'" class="logo">Texts<em>n</em>Lyrics.</a><div class="sub-logo">Litterärt källarkiv</div><nav class="nav" aria-label="Huvudmeny">'+nav.map(function(x){return '<a href="'+go(x[0])+'" class="'+(x[0]===PAGE?"active":"")+'">'+esc(x[1])+'</a>'}).join("")+'</nav><div class="side-label">Artistprofiler</div><nav class="nav">'+["daddy-ferma","linus-fast","lyrical-bonde"].map(function(id){return '<a href="'+ROOT+'artists/'+id+'.html">'+esc(id.replace(/-/g," "))+'</a>'}).join("")+'</nav><div class="side-foot">'+a("https://github.com/Hybrismannen/Texts-n-Lyrics","Källarkiv på GitHub")+'</div></aside><main class="main"><a class="skip-link" href="#view">Hoppa till innehåll</a><div class="topline"><span class="crumb">Arkiv / '+esc(names[PAGE]||"Översikt")+'</span><span class="status">Versionshanterat källunderlag</span></div><div id="view" aria-busy="true">Läser källregistret …</div><footer class="footer">Textkällor ≠ individuella verk. Artistomnämnanden ≠ upphovskreditering. '+a(url("wiki/Texts-Index.md"),"Individuella wiki-sidor")+'</footer></main></div>';
}
function linkGrid(){var pages=[["works","Källtexter"],["homes","Alla verkshem och källstatus"],["artists","Artistprofiler"],["genres","Form och genre"],["themes","Tematiska nivåer"],["words","Ord, fraser, kontexter"],["figures","Figurer"],["quality","Källkontroll"],["wp02","WP02-författarskapsanalys"]];return '<div class="list-links">'+pages.map(function(x){return '<a href="'+go(x[0])+'">'+esc(x[1])+' →</a>'}).join("")+"</div>"}

function journeyDashboard(){
var items=[["01","Läs ett verk","Sök titlar, originaltext och källanalys.","works"],["02","Utforska författarskapet","Följ artistidentiteter, genrer, teman och språk.","artists"],["03","Granska kunskapsläget","Följ källstatus, rättigheter och analysens osäkerhet.","quality"]];
return '<section class="block dashboard-journeys" aria-labelledby="journey-title"><p class="section-eyebrow">Tre ingångar</p><h2 id="journey-title">Vad vill du utforska?</h2><p class="block-note">Olika vägar genom samma källbundna arkiv.</p><div class="journey-grid">'+items.map(function(x){return '<a class="journey-card" href="'+go(x[3])+'"><span class="journey-no">'+x[0]+'</span><strong>'+esc(x[1])+'</strong><span>'+esc(x[2])+'</span><span class="journey-action">Öppna →</span></a>'}).join("")+'</div></section>';
}
function quickSearch(){
return '<form class="quick-search" role="search" method="get" action="'+go("works")+'"><label for="quick-q">Sök i textarkivet</label><div class="search-line"><input id="quick-q" name="q" type="search" placeholder="Titel, ord eller formulering" required><button class="button dark" type="submit">Sök verk</button></div><p class="tiny muted">Källbundet textindex med separata original och analysdokument.</p></form>';
}
function integrityPanel(){
var s=state.repoStatus||{},h=s.home_status||{},stats0=[["Kanoniska källor",s.canonical_sources],["Verkshem",s.work_homes],["Fulltextluckor",h.awaiting_original],["Författargodkända analyser",s.author_approved||0]];
return '<section class="block integrity-panel"><p class="section-eyebrow">Källintegritet</p><h2>Arkivets läge</h2><p class="block-note">Originalfiler, verk, redaktionella tolkningar och publikationer är olika enheter.</p><dl class="integrity-grid">'+stats0.map(function(x){return '<div><dt>'+esc(x[0])+'</dt><dd>'+fmt(x[1])+'</dd></div>'}).join("")+'</dl><p class="integrity-state"><strong>Author Lock / RefA HOLD</strong> · Ingen AI-tolkning behandlas som författargodkänd.</p><div class="button-row"><a class="button secondary" href="'+go("quality")+'">Granska källstatus</a><a class="button secondary" href="'+go("wp02")+'">WP02-analyser</a></div></section>';
}
function home(){
var a0=state.atlas,qa=state.qa,s=a0.summary,ds=a0.documents;
pane("view",title("Ett författarskap.<br><span>Många litterära röster.</span>","Källtroget arkiv, språkliga mönster och analyser på författar-, artist-, genre- och textnivå.")
+journeyDashboard()+quickSearch()+integrityPanel()+stats([["Unika textkällor",s.canonical_unique_texts],["Verkshem inkl. saknade original",state.homes.homes],["Deltextblock",a0.subworks.length],["Källankrade närläsningar",qa.source_checked_interpretations]])
+'<div class="sections"><div class="grid2">'+box("Genre- och formgrupper",chart(groupGenres(ds),"",10),"Från arkivplacering; inte slutligt validerad genre.")+box("Tematiska signaler",chart(groupThemes(ds),"gold",10),"Flera motiv kan anges för en och samma text.")+"</div>"
+box("Aktuell korpusrevision",stats([["Källtextfiler",state.repoStatus.physical_source_files],["Versioner och kopior",state.repoStatus.excluded_versions],["Fulltextluckor",state.repoStatus.home_status.awaiting_original],["Redaktionella transkriptioner",state.repoStatus.home_status.editorial_only]])+'<p>Datakälla: '+esc(state.repoStatus.source_ref)+' · Author Lock / RefA HOLD. '+a(url("reports/REPOSITORY-STATUS.md"),"Fullständigt kontrollkvitto")+'</p>')
+box("WP02 · Författarskapsanalys",'<p>R01–R10, källtäckning, publiceringsmatchning och verifieringsgrindar. Analysförslag; Author Lock / RefA HOLD.</p>'+a(go("wp02"),"Öppna WP02-dashboarden →"))
+box("Utforska på flera nivåer",linkGrid(),"Varje mätvärde går att följa till en källfil eller ett textspecifikt analysschema.")
+'<div class="grid2">'+box("Lexikala särdrag",chart(contentFreq(ds,14),"blue",14),"Interaktiv lokal ordanalys; stopplista och råtexttokenisering kan skilja sig från den statiska korpusstatistiken. Ordformerna är inte lemmatiserade.")+
box("Redaktionell täckning",stats([["AI-källkontrollerade",qa.source_checked_interpretations],["Återstår",qa.unreviewed],["Attribuerade Daddy Ferma",qa.artist_confirmed["daddy-ferma"]||0],["Osäkra omnämnanden Daddy Ferma",qa.artist_mentions_only["daddy-ferma"]||0]])+a(url("wiki/Quality-Overview.md"),"Öppna granskningsdashboarden →"))+"</div></div>");
}
function literaryRights(){return '<div class="notice literary-rights"><strong>'+esc("© Linus Fast. Alla rättigheter förbehållna / All rights reserved.")+'</strong><p>'+esc("Linus Fast är upphovsperson och rättighetsinnehavare till sin egen litterära text enligt författardeklarationen den 2 december 2026. Ingen generell licens för kopiering, återpublicering, bearbetning, översättning, kommersiell användning eller AI-träning upplåts. Rätten till exemplarframställning för text- och datautvinning förbehålls i den mån lagen medger. Lagstadgade undantag, gällande avtal och bindande plattformsvillkor respekteras. Tredjepartsmaterial omfattas inte.")+'</p><strong>'+esc("AUTHOR LOCK · LINUS FAST ONLY · ORIGINALTEXT LÅST")+'</strong><p>'+esc("Ingen ändring av ord, stavning, interpunktion, radbrytning, struktur, titel eller litterär formulering, genom AI eller människa, får införas som auktoriserad text utan Linus Fasts uttryckliga, versionsspecifika godkännande. Analys och ändringsförslag hålls åtskilda från originalet. Låset är en styrregel; teknisk verkställighet beror på aktiverad granskningsgrind och branch protection.")+'</p>'+a(url("AUTHOR-LOCK.md"),"Author Lock")+' · '+a(url("COPYRIGHT.md"),"Fullständig rättighetsdeklaration")+' · '+a(url("harp/AUTHORSHIP-AND-RIGHTS.json"),"HARP – författarintyg")+'</div>'}
function details(d){
if(!d)return '<div class="empty">Välj en textenhet.</div>';
var a0=['<h3>'+esc(d.title)+'</h3>','<p class="muted tiny">'+esc(d.genre)+' · '+fmt(d.tokens)+' ord · '+esc(d.editorial_review_status)+'</p>',
'<div class="button-row">'+a(sourcePage(d),"Öppna .md-analys")+a(url(d.original),"Originalfil")+'</div>',
'<p>Artistkredit: <b>'+esc(d.publication_credit_id||"Inte styrkt")+'</b>. Osäkra omnämnanden: '+esc((d.tentative_performer_ids||[]).join(", ")||"Inga")+'.</p>',tagList(Object.keys(d.auto_themes||{}))];
if(d.editorial)a0.push('<div class="editorial"><strong>Källankrad tolkning (AI-granskad, ej mänskligt godkänd)</strong><p>'+esc(d.editorial.note||d.editorial.focus)+'</p></div>');
a0.push('<details><summary>Läs tillgänglig text i arkivet</summary><div class="text-preview full">'+esc(d.full_text||"Läsversion saknas")+'</div>'+literaryRights()+'</details>');
return a0.join("");
}
function works(){
var ds=state.atlas.documents,gen=[...new Set(ds.map(function(d){return d.genre}))].sort();
var form='<div class="controls"><div class="control search"><label for="q">Sök i text och titel</label><input id="q" type="search" placeholder="Sök på ord, tema eller titel"></div><div class="control"><label for="genre">Form/källgrupp</label><select id="genre"><option value="">Alla</option>'+gen.map(function(g){return '<option>'+esc(g)+'</option>'}).join("")+'</select></div><div class="control"><label for="role">Artistkredit</label><select id="role"><option value="">Alla</option><option value="linus-fast">Linus Fast</option><option value="daddy-ferma">Daddy Ferma</option><option value="lyrical-bonde">Lyrical Bonde</option><option value="hy-the-man">The Hy The Man</option><option value="trubadur-o">Trubadur O</option><option value="none">Ej tilldelad kredit</option></select></div></div>';
pane("view",title("Alla textkällor.<br><span>En spårbar katalog.</span>","Sök bland deduplicerade originaltextkällor och gå ned till deras individuella Markdown-sidor.")
+stats([["Kanoniska källor",ds.length],["Deltextblock",state.atlas.subworks.length],["Chattreferenser",state.atlas.pending_chat_titles.length],["Verkshem i registret",state.homes.homes]])
+box("Sök och jämför",form+'<p class="tiny muted" id="work-count" role="status"></p><div class="split"><div id="work-list"></div><aside class="block work-detail" id="work-detail"></aside></div>')+
box("Delverk och ännu osäkrade original",'<p>Deltextblock granskas separat och räknas inte igen i totalsumman. Historiska chattitlar är referenser, inte importerade original.</p>'+a(url("wiki/Texts-Index.md"),"Alla individuella textenheter och källkontrollsidor →")));
function update(){
var q=document.getElementById("q").value.toLocaleLowerCase("sv-SE"),g=document.getElementById("genre").value,role=document.getElementById("role").value;
var selected=ds.filter(function(d){return (!q||(d.title+" "+d.full_text).toLocaleLowerCase("sv-SE").includes(q))&&(!g||d.genre===g)&&(!role||(role==="none"?!d.publication_credit_id:d.publication_credit_id===role))});
document.getElementById("work-count").textContent=fmt(selected.length)+" textkällor matchar urvalet. Samtliga visas.";
pane("work-list",selected.map(function(d){return '<button class="work-item" type="button" data-id="'+esc(d.id)+'"><strong>'+esc(d.title)+'</strong><span class="muted tiny">'+esc(d.genre)+' · '+fmt(d.tokens)+' ord</span></button>'}).join("")||'<p class="empty">Inga träffar.</p>');
pane("work-detail",details(selected[0]));
document.querySelectorAll(".work-item").forEach(function(el){el.onclick=function(){pane("work-detail",details(ds.find(function(d){return d.id===el.dataset.id})))}})
}
["q","genre","role"].forEach(function(id){var el=document.getElementById(id);el.addEventListener(id==="q"?"input":"change",update)});
var startQuery=new URLSearchParams(location.search).get("q");if(startQuery)document.getElementById("q").value=startQuery;
update();
}
function homes(){
var data=state.homes,all=data.works.slice(),types=[
["","Alla textenheter"],["source_available","Fulltext – kanoniskt original"],
["section_available","Delverk i samlingsfil"],
["editorial_only","Endast redaktionell transkription"],
["external_text_read","Fulltext läst i extern källa"],["composite_work","Sammansatt verk"],["awaiting_original","Fulltext ej inhämtad"]];
var filterBox='<div class="controls"><div class="control search"><label for="hq">Sök titel, källfil eller ID</label><input id="hq" type="search" placeholder="Sök bland '+fmt(all.length)+' verkshem"></div>'+
'<div class="control"><label for="hs">Källstatus</label><select id="hs">'+types.map(function(x){return '<option value="'+esc(x[0])+'">'+esc(x[1])+'</option>'}).join("")+'</select></div></div>';
var creditNames={"daddy-ferma":"Daddy Ferma","lyrical-bonde":"Lyrical Bonde","linus-fast":"Linus Fast","hy-the-man":"The Hy The Man","trubadur-o":"Trubadur O","unassigned":"Ej tilldelad"};
filterBox=filterBox.replace(/<\/div><\/div>$/,'</div><div class="control"><label for="hc">Artist-/författarkreditering</label><select id="hc"><option value="">Alla</option>'+Object.keys(creditNames).map(function(k){return '<option value="'+esc(k)+'">'+esc(creditNames[k])+'</option>'}).join("")+'</select></div></div>');
var sum=data.status_counts;
pane("view",title("Varje text har ett hem.<br><span>Oavsett källbärare.</span>",
"En genomgående katalog där du kan se text, metadata, analyser och exakt vilka original som är verifierade. Antalet katalogposter är inte antalet självständiga litterära verk.")
+stats([["Katalogposter",data.homes],["Fulltextkällor",sum.source_available],["Deltexter",sum.section_available],["Fulltext ej inhämtad",sum.awaiting_original]])
+box("Hela författarskapets textenheter",filterBox+
'<p id="hcount" class="muted tiny" role="status"></p><div id="hlist"></div><div class="button-row"><button id="hmore" class="work-item" type="button">Visa fler träffar</button></div>',
"Titlar från tidigare chattar och Apple Anteckningar finns separat även när fulltext ännu inte inhämtats.")
+box("Källstatus – principer",
'<p><strong>Kanonisk fulltext</strong> analyseras direkt. <strong>Delverk</strong> räknas redan i sin samlingsfil. <strong>Redaktionella transkriptioner</strong> är inte säkrade original. <strong>Titelreferenser</strong> får endast metadata, inte fabricerad litterär analys.</p>'+
'<div class="list-links">'+a(url("wiki/Verkshem.md"),"Fullständigt Markdown-register")+a(url("wiki/Publika-verk.md"),"Publika verk och medverkanden")+a(url("docs/data/work_metadata.json"),"Metadataregister")+a(url("catalog/COVERAGE_GAPS.md"),"Dokumenterade källuckor")+a(url("wiki/Review-Queue.md"),"Granskade tolkningar")+'</div>'));
var limit=all.length,current=[];
function refresh(reset){
if(reset)limit=all.length;
var q=document.getElementById("hq").value.toLocaleLowerCase("sv-SE"),status=document.getElementById("hs").value,credit=document.getElementById("hc").value;
current=all.filter(function(w){
return (!status||w.status===status)&&(!credit||(w.publication_credit_id||"unassigned")===credit)&&(!q||[w.title,w.id,w.original,w.segment_source,creditNames[w.publication_credit_id],...(w.screenshot_titles||[])].filter(Boolean).join(" ").toLocaleLowerCase("sv-SE").includes(q))
});
document.getElementById("hcount").textContent=fmt(current.length)+" katalogposter matchar urvalet. Visar "+fmt(Math.min(limit,current.length))+".";
var shown=current.slice(0,limit);
pane("hlist",shown.length?rows(["Verkshem","Källstatus","Kreditering","Original","Textbelägg"],shown.map(function(w){
var statusText=({source_available:"Fulltext finns",section_available:"Deltext – preliminär",editorial_only:"Redaktionell utgåva",external_text_read:"Fulltext läst i extern källa",composite_work:"Sammansatt verk",awaiting_original:"Fulltext saknas"})[w.status]||w.status;
var note=w.public_event?"Publikt verk / Google Drive":(w.screenshot_titles||[]).length?"Apple Anteckningar":(w.chat_ref_indices||[]).length?"Tidigare chattreferens":"–";
return [a(url(w.page),w.title),esc(statusText),esc(creditNames[w.publication_credit_id]||"Ej tilldelad"),w.original?a(url(w.original),"Visa original"):"–",esc(note)]
})):'<p class="empty">Inga matchande textenheter.</p>');
document.getElementById("hmore").style.display=limit<current.length?"inline-block":"none";
}
document.getElementById("hq").addEventListener("input",function(){refresh(true)});
document.getElementById("hs").addEventListener("change",function(){refresh(true)});
document.getElementById("hc").addEventListener("change",function(){refresh(true)});
document.getElementById("hmore").onclick=function(){limit+=45;refresh(false)};
refresh(true);
}

function chooseDocs(){return state.atlas.documents.filter(function(d){return !ARTIST||(ARTIST==="linus-fast"?d.publication_credit_id==="linus-fast":d.performer_ids?.includes(ARTIST))})}
function artist(){
var a0=state.atlas,profiles=a0.artist_metadata, profile=profiles.find(function(p){return p.id===ARTIST})||profiles[0];
if(!ARTIST){pane("view",title("Artistprofiler.<br><span>En katalog över röster.</span>","Krediterade kanoniska källtexter; noll betyder att ingen sådan källa är registrerad i aktuell korpus, inte att artisten saknar produktion.")+stats([["Kanoniska källtexter",a0.documents.length],["Ej tilldelad kredit",a0.documents.filter(d=>!d.publication_credit_id).length]])+box("Registrerade personae",'<div class="alias-list">'+profiles.map(function(p){var ds=a0.documents.filter(d=>d.publication_credit_id===p.id);return '<a class="alias-card" href="'+ROOT+'artists/'+esc(p.id)+'.html"><h3>'+esc(p.title)+'</h3><span class="number">'+fmt(ds.length)+'</span><p>Kanoniska källor · '+fmt(ds.reduce((n,d)=>n+d.tokens,0))+' ord</p></a>'}).join("")+'</div>'));return;}
var id=ARTIST||profile.id, ap=a0.artists[id], ds=a0.documents.filter(function(d){return d.publication_credit_id===id});
var mentions=a0.documents.filter(function(d){return d.tentative_performer_ids?.includes(id)});
var links='<div class="subnav">'+profiles.map(function(p){return '<a class="'+(p.id===id?"active":"")+'" href="'+ROOT+'artists/'+p.id+'.html">'+esc(p.title)+'</a>'}).join("")+'</div>';
pane("view",title(esc(profile.title)+".<br><span>Ord och uttryck.</span>",ap.description)
+links+(ds.length?"":'<p class="notice">Inga kanoniska källtexter med denna effektiva kredit i aktuell korpus. Det är inte ett omdöme om artistens samlade produktion.</p>')+stats([["Källor med accepterad attributering",ds.length],["Ordförekomster",ds.reduce(function(n,d){return n+d.tokens},0)],["Osäkra namnträffar",mentions.length],["Källfamiljer",groupGenres(ds).length]])
+'<div class="sections"><div class="grid2">'+box("Genre-/formfördelning",chart(groupGenres(ds),"",12))+box("Tematisk profil",chart(groupThemes(ds),"gold",12))+'</div>'
+box("Artistens lexikon",chart(contentFreq(ds,20),"blue",20),"Interaktiv lokal ordanalys i den krediterade delkorpusen; stopplista och råtexttokenisering skiljer sig från korpusrapportens.")
+box("Källor med tydligare artistbelägg",rows(["Titel","Form","Ord","Läs"],ds.map(docRow)))+
box("Osäkra omnämnanden i andra textkällor",mentions.length?rows(["Titel","Form","Källsida"],mentions.map(function(d){return [esc(d.title),esc(d.genre),a(sourcePage(d),"Öppna källanalysen")]})):'<p class="muted">Inga registrerade osäkra omnämnanden.</p>',"De osäkra namnträffarna ingår inte i statistiken ovan.")
+'</div>');
}
function genres(){
var ds=state.atlas.documents,groups=groupGenres(ds);
pane("view",title("Genrer och former.<br><span>Textens miljö.</span>","Välj en källfamilj och jämför språk, motiv, omfång och original.")
+stats([["Källfamiljer",groups.length],["Unika textkällor",ds.length]])+
box("Arkivfamiljer",chart(groups,"",12))+
box("Fördjupa en grupp",'<div class="controls"><div class="control"><label for="group">Källfamilj</label><select id="group">'+groups.map(function(x){return '<option>'+esc(x[0])+'</option>'}).join("")+'</select></div></div><div id="group-detail"></div>'));
function update(){var group=document.getElementById("group").value,sub=ds.filter(function(d){return d.genre===group});
pane("group-detail",stats([["Textkällor",sub.length],["Ordförekomster",sub.reduce(function(n,d){return n+d.tokens},0)],["Medianlängd (ord)",median(sub.map(function(d){return d.tokens}))]])+
'<div class="grid2">'+box("Tematiska signaler",chart(groupThemes(sub),"gold",10))+box("Ordfrekvens",chart(contentFreq(sub,12),"blue",12))+'</div>'+box("Individuella textenheter",rows(["Titel","Form","Ord","Källa"],sub.map(docRow))))}
document.getElementById("group").onchange=update;update();
}
function median(arr){if(!arr.length)return 0;arr=arr.slice().sort(function(a,b){return a-b});var i=Math.floor(arr.length/2);return arr.length%2?arr[i]:Math.round((arr[i-1]+arr[i])/2)}
function themes(){
var ds=state.atlas.documents,tem=groupThemes(ds),topic=groupSubjects(ds);
pane("view",title("Teman och ämnen.<br><span>Betydelser i förändring.</span>","Automatiska temamarkörer skiljs från litterär närläsning och källbelagda tolkningar.")
+'<div class="grid2">'+box("Tematiska markörer",chart(tem,"gold",10))+box("Ämnen",chart(topic,"blue",10))+'</div>'
+box("Fördjupa motivet",'<div class="controls"><div class="control"><label for="theme">Tema</label><select id="theme">'+tem.map(function(x){return '<option>'+esc(x[0])+'</option>'}).join("")+'</select></div></div><div id="theme-detail"></div>')+
'<div class="notice">Nyckelordsklassning fångar inte nödvändigtvis allegorier, metaforer eller indirekt samhällskritik. Tolkningar måste kontrolleras mot hela texten.</div>');
function update(){var k=document.getElementById("theme").value,sub=ds.filter(function(d){return d.auto_themes&&Object.prototype.hasOwnProperty.call(d.auto_themes,k)});
pane("theme-detail",stats([["Källtexter",sub.length],["Andel av korpusen",Math.round(100*sub.length/ds.length)]])+
box("Gemensamma ämnesmarkörer",chart(groupSubjects(sub),"blue",12))+
box("Texter där temat har ordträffar",rows(["Källa","Genre","Ord","Analys"],sub.map(docRow))))}
document.getElementById("theme").onchange=update;update();
}
function words(){
var ds=state.atlas.documents;
pane("view",title("Semantisk ordatlas.<br><span>En lexikal karta.</span>","Analysera ordformernas förekomst och spridning, och öppna de textrader där de faktiskt används.")
+box("Filter och ordsökning",'<div class="controls"><div class="control"><label for="ww">Ordform</label><input id="ww" type="search" value="love"></div><div class="control"><label for="wg">Genre</label><select id="wg"><option value="">Alla</option>'+groupGenres(ds).map(function(x){return '<option>'+esc(x[0])+'</option>'}).join("")+'</select></div><div class="control"><label for="wa">Artist</label><select id="wa"><option value="">Alla</option><option value="linus-fast">Linus Fast</option><option value="daddy-ferma">Daddy Ferma</option><option value="lyrical-bonde">Lyrical Bonde</option><option value="hy-the-man">The Hy The Man</option></select></div></div><div id="word-detail"></div>'));
var params=new URLSearchParams(location.search);if(params.has("word"))document.getElementById("ww").value=params.get("word");if(params.has("artist"))document.getElementById("wa").value=params.get("artist");
function update(){
var w=document.getElementById("ww").value.trim().toLocaleLowerCase("sv-SE");
var gen=document.getElementById("wg").value,artist=document.getElementById("wa").value;
var sub=ds.filter(function(d){return (!gen||d.genre===gen)&&(!artist||d.publication_credit_id===artist)});
var top=contentFreq(sub,30);
var ln=[];var docs=0,occ=0;
sub.forEach(function(d){var found=false;(d.full_text||"").split("\n").forEach(function(line){var ws=tok(line),n=ws.filter(function(x){return x===w}).length;if(n){occ+=n;found=true;if(ln.length<35)ln.push({text:line,doc:d})}});if(found)docs++});
var lines=ln.map(function(x){return '<div class="context"><div>'+esc(x.text)+'</div><small>'+a(sourcePage(x.doc),x.doc.title)+'</small></div>'}).join("")||'<p class="empty">Inga belagda textrader i urvalet.</p>';
pane("word-detail",stats([["Källfiler",sub.length],["Ordförekomster för valt ord",occ],["Antal filer med ordet",docs],["Ordförekomster i urval",sub.reduce(function(a,b){return a+b.tokens},0)]])+
'<div class="grid2">'+box("Vanligaste innehållsord",chart(top,"blue",22),"Interaktiv råtexttokenisering och lokal stopplista; jämför inte direkt med rapportens rensade korpusmått.")+box("Belagda kontextlinjer",lines,"Direkta utdrag, inte syntetiska exempel.")+'</div>'+
a(url("wiki/Semantik.md"),"Metod och komplett språklig statistik →"));
}
["ww","wg","wa"].forEach(function(id){document.getElementById(id).addEventListener(id==="ww"?"input":"change",update)});update();
}
function figures(){
var groups=[["Daddy Ferma","daddy ferma"],["Lyrical Bonde","lyrical bonde"],["Mr Pan","mr pan"],["Klara","klara"],["Pegasus","pegasus"],["Icarus","icarus"],["Santa","santa"],["Jah Cure","jah cure"],["The Hatter","the hatter"],["Jim Crow","jim crow"]];
var ds=state.atlas.documents, found=groups.map(function(x){return [x[0],ds.filter(function(d){return d.full_text?.toLocaleLowerCase("sv-SE").includes(x[1])})]});
pane("view",title("Figurer och röster.<br><span>Återkommande namn.</span>","Ett urval explicit namngivna personer, figurer och artistpersonae. Namnträffar är inte bevis för huvudperson eller upphov.")
+box("Källbelagd närvaro",chart(found.map(function(x){return [x[0],x[1].length]}),"",12))+
box("Källa för varje figur",found.map(function(x){return '<details><summary>'+esc(x[0])+' ('+fmt(x[1].length)+' källfiler)</summary>'+rows(["Text","Arkivfamilj","Källanalys"],x[1].map(function(d){return [esc(d.title),esc(d.genre),a(sourcePage(d),"Öppna")]}))+'</details>'}).join("")) );
}
function quality(){
var q=state.qa,s=state.atlas.summary;
pane("view",title("Källor och kvalitet.<br><span>Varje påstående har en status.</span>","Redovisning av deduplicering, attribuering, redaktionell validering och återstående osäkerheter.")
+stats([["Unika källtexter",q.canonical_sources],["Källankrade tolkningar",q.source_checked_interpretations],["Återstår att närläsa",q.unreviewed],["Identifierade deltextblock",q.provisional_segments]])
+'<div class="sections"><div class="grid2">'+box("Artistkreditering – säkerställda textkopplingar",chart(fromObj(q.artist_confirmed),"",10),"Författarens genre- och språkregel eller belagd källkredit.")+
box("Omnämnanden utan attribuering",chart(fromObj(q.artist_mentions_only),"gold",10),"Förekomst i löptext räknas inte automatiskt till artiststatistiken.")+"</div>"+
box("Arkivets räkneregler",rows(["Enhet","Antal","Innebörd"],[
["Originalfiler",fmt(s.physical_original_files),"Fysiska filer i originals/"],
["Kanoniska textkällor",fmt(q.canonical_sources),"Endast dessa räknas i ordstatistiken"],
["Versioner och kopior",fmt(s.excluded_duplicate_or_version),"Bevaras men dubbelräknas inte"],
["Deltextblock",fmt(q.provisional_segments),"Får sidor men ger inte ytterligare korpusord"],
["Historiska chattreferenser",fmt(s.register_references),"Inte antalet saknade fulltexter"],["Titelposter utan fulltext",fmt(state.homes.status_counts.awaiting_original),"Aktuell källstatus"],["Redaktionella transkriptioner",fmt(state.homes.status_counts.editorial_only),"Originalversion inte verifierad"],
["Mänskligt godkända tolkningar",fmt(q.human_approved),"Inga godkännanden har antagits"]].map(function(x){return x.map(esc)})))+
box("Spårbar kvalitetsrevision",'<div class="list-links">'+[
["wiki/Quality-Overview.md","Samlad kvalitetsdashboard"],["wiki/Attribution-Review.md","Artistattribuering"],["wiki/Segmentation-Review.md","Verkgränser"],["wiki/Version-Candidates.md","Textvarianter och återbruk"],["wiki/Review-Queue.md","Redaktionell kö"],["wiki/Deep-Method.md","Analysramverk"],["analytics/unique_text_index.json","Originalregister"]
].map(function(x){return a(url(x[0]),x[1])}).join("")+"</div>")+'</div>');
}
async function load(path){var r=await fetch(ROOT+"data/"+path,{cache:"no-cache"});if(!r.ok)throw Error(path+": HTTP "+r.status);return r.json()}
async function publicationIntelligence(){
var d=await load("publication_intelligence.json"), ps=d.publications, ws=d.works;
function opts(values){return '<option value="">Alla</option>'+values.map(x=>'<option value="'+esc(x)+'">'+esc(x)+'</option>').join("")}
var regions=[...new Set(ps.map(p=>p.region).filter(Boolean))].sort(),forms=[...new Set(ps.flatMap(p=>p.genres))].sort();
function matchForm(f,p){
if(p.genres.includes(f))return true;
if(["song_lyric","spoken_word","performance"].includes(f))return false;
var seen=new Set();while(f&&!seen.has(f)){seen.add(f);f=d.taxonomy.forms.find(x=>x.id===f)?.broader;if(p.genres.includes(f))return true}return false;
}
pane("view",title("Publication Intelligence.<br><span>Publiceringsbibliotek.</span>","Redaktionell upptäckt och källbundna manusvägar. Ingen post är klar för inskick. Inga manus skickas från denna sida.")
+stats([["Publikationer",d.summary.publications],["Primärprofiler (cachade)",d.summary.declared_profiles],["Manusvägar",d.summary.routes],["Live-verifierade calls",d.summary.live_calls],["Verkshem",d.summary.work_homes]])
+box("Sök och filtrera",'<div class="controls"><div class="control"><label for="pq">Publikation eller fokus</label><input id="pq" type="search"></div><div class="control"><label for="pf">Form</label><select id="pf">'+opts(forms)+'</select></div><div class="control"><label for="pr">Region</label><select id="pr">'+opts(regions)+'</select></div><div class="control"><label for="pe">Evidens / typ</label><select id="pe"><option value="">Alla</option><option value="primary">Primärprofil</option><option value="paidfree">Rapporterat betald + avgiftsfri</option><option value="reprint">Undantag för tidigare delning</option></select></div></div><div class="control"><label for="pw">Matcha från verkshem (preliminär form)</label><select id="pw"><option value="">Inget valt</option>'+ws.filter(w=>w.form_suggestions.length&&w.source_status!=="awaiting_original").map(w=>'<option value="'+esc(w.work_id)+'">'+esc(w.title)+'</option>').join("")+'</select></div><div id="pub-results"></div><button id="pub-more" type="button">Visa fler</button>','Äldre data är endast upptäcktsdata. Primärprofiler från cachade officiella sidor måste kontrolleras på nytt.')
+box("Källor och drift",a(url("publication-library/registry/registry.json"),"Kanoniskt register och fältevidens")+" · "+a(url("publication-library/SOURCE-GOVERNANCE.md"),"Källgovernance")+" · "+a(url("publication-library/USER-GUIDE.md"),"Användarguide"))
+box("Historiska calls",rows(["Titel","Deadline","Status"],d.calls.map(c=>[esc(c.title),esc(c.closes_on),esc(c.status)])),"Daterade avslutade utlysningar; ingen aktuell öppettid påstås."));
var limit=30;
function update(){
var q=document.getElementById("pq").value.toLowerCase(), f=document.getElementById("pf").value, reg=document.getElementById("pr").value, e=document.getElementById("pe").value,w=ws.find(x=>x.work_id===document.getElementById("pw").value);
var filtered=ps.filter(p=>(!q||[p.name,p.focus,p.region,...p.genres].join(" ").toLowerCase().includes(q))&&(!f||p.genres.includes(f))&&(!reg||p.region===reg)&&(!w||w.form_suggestions.some(f=>matchForm(f,p)))&&(!e||e==="primary"&&p.level==="declared_primary"||e==="paidfree"&&p.routes.some(r=>r.rules.fee?.amount===0&&(r.rules.payment?.amount>0||r.rules.payment?.min>0))||e==="reprint"&&p.routes.some(r=>["self_sharing_allowed_not_curated","personal_blog_or_defunct_magazine_exception"].includes(r.rules.prior_publication))));
function overlap(p){return w?w.theme_suggestions.filter(t=>p.tags.includes(t)).length:0}
filtered.sort((a,b)=>(a.level==="declared_primary"?0:1)-(b.level==="declared_primary"?0:1)||overlap(b)-overlap(a)||a.name.localeCompare(b.name));
pane("pub-results",'<p class="block-note">'+fmt(filtered.length)+' kandidater. '+(w?'Valt verk: '+esc(w.title)+' — formförslag, ej författargodkänt. ':'')+'Alla matchningar HOLD.</p>'+filtered.slice(0,limit).map(p=>'<details><summary>'+esc(p.name)+' · '+esc(p.region||"okänd")+' · '+esc(p.level)+'</summary>'+tagList(p.genres)+'<p>'+esc(p.focus||"Redaktionellt fokus måste verifieras oberoende.")+'</p>'+(p.url?a(p.url,"Officiell källsida"):"")+'<p><small>'+esc(p.id)+' · '+esc(p.evidence_ids.join(", "))+'</small></p>'+p.routes.map(r=>'<details><summary>'+esc(r.kind+" "+r.forms.join(", "))+' — HOLD</summary>'+rows(["Regel","Rapporterat värde"],Object.entries(r.rules).map(([k,v])=>[esc(k),esc(v===null?"okänt":typeof v==="object"?JSON.stringify(v):v)]))+'<small>'+esc(r.evidence_ids.join(", "))+'</small></details>').join("")+'<details><summary>Omvänd sökning: verkshem med motsvarande formförslag (max 20)</summary>'+ws.filter(w=>w.source_status!=="awaiting_original"&&w.form_suggestions.some(f=>matchForm(f,p))).slice(0,20).map(w=>'<p>'+a(url(w.source_page),w.title)+' · HOLD</p>').join("")+'</details></details>').join(""));
document.getElementById("pub-more").hidden=filtered.length<=limit;
}
["pq","pf","pr","pe","pw"].forEach(id=>document.getElementById(id).addEventListener(id==="pq"?"input":"change",()=>{limit=30;update()}));
document.getElementById("pub-more").onclick=()=>{limit+=30;update()};update();
}

async function wp02(){
var s=await load("wp02_summary.json"),p=s.publication_registry;
var reportBase=GH+"reports/WP02/";
var reports=["R01-Corpus-Analysis","R02-Individual-Analysis","R03-Thematic-Atlas","R04-Stylistics-Linguistic-Identity","R05-Philosophical-Universe","R06-Chronological-Development","R07-Intertextuality-Versions","R08-Editorial-Assessment","R09-Publication-Matching","R10-Complete-Authorial-Profile"];
var list='<div class="list-links">'+reports.map(function(n){return a(reportBase+n+".md",n.replace(/-/g," "));}).join("")+'</div>';
function pct(n,d){return d?new Intl.NumberFormat("sv-SE",{style:"percent",maximumFractionDigits:1}).format(n/d):"—";}
pane("view",title("WP02 · Författarskapsanalys","Redaktionellt analysförslag · RefA HOLD. Arkivets införlivande är inte författargodkännande av analysen.")
+stats([["Kanoniska källtexter",s.canonical_sources],["Verkshem",s.work_homes],["Rapporter",s.report_count],["Författargodkända",s.author_approved]])
+'<div class="sections">'
+box("Analysens täckning",stats([["Nya individuella närläsningar",s.new_readings],["Tidigare läsningar: ankarkontroll",s.prior_readings_anchor_revalidated],["Kanoniska textankare",s.canonical_anchor_count],["Kompletterande ankare",s.supplementary_anchor_count]])+'<p>Individuella AI-läsningar: '+esc(pct(s.new_readings+s.prior_readings_anchor_revalidated,s.canonical_sources))+' av den registrerade kanoniska korpusen. Författargodkända: '+esc(pct(s.author_approved,s.canonical_sources))+'. Ankarkontroll är inte en ny oberoende helhetsläsning.</p>')
+box("Korpus och källstatus",stats([["Ordformer (förekomster)",s.word_tokens],["Distinkta ordformer",s.distinct_wordforms],["Exakta redaktionella temaetiketter",s.themes],["Saknad fulltext",s.missing_fulltext],["Separata transkriptionsläsningar",s.editorial_readings],["Versioner",s.versions_read],["Delverksläsningar",s.segment_readings],["Sammansatt komposition",s.composite_readings]])+'<p>Verkshem är inte synonymt med verifierat unika verk. '+esc(s.without_exact_app_date)+' av '+esc(s.work_homes)+' verkshem saknar exakt observerat appdatum; appdatum är inte kompositionsdatum.</p>')
+box("Publiceringsintelligens",stats([["Publikationer",p.publications],["Deklarerade primärprofiler",p.declared_profiles],["Registrerade rutter",p.routes],["Verifierat öppna calls",p.live_calls],["Verkshem med formkandidater",s.matched_work_count],["Kandidatpar",s.candidate_pairs],["READY",s.publication_ready]])+'<p>'+esc(pct(s.matched_work_count,s.work_homes))+' av verkshemmen har formkandidater. Kandidatpar är upptäcktsresultat, inte lämplighetsrankning eller verifierad behörighet. Ingen ny extern kontroll i WP02.</p>')
+box("R01–R10 · Rapporter",list+'<p>'+a(reportBase+"README.md","Rapportindex")+' · '+a(reportBase+"STATUS-AUDIT-2026-12-04.md","Status- och kvalitetsanalys 2026-12-04")+'</p>')
+box("Öppna grindar och avgränsningar",'<ul>'+s.limitations.map(function(x){return '<li>'+esc(x)+'</li>';}).join("")+'</ul><p>'+a("https://github.com/Hybrismannen/Texts-n-Lyrics/pull/11","PR #11 · exakt revision och CI-status")+'</p>')+'</div>');
}
async function boot(){
try{
var repoStatus=await load("repository_status.json");
if(!repoStatus.source_ref)throw Error("Källrevision saknas");
GH="https://github.com/Hybrismannen/Texts-n-Lyrics/blob/"+repoStatus.source_ref+"/";
state.repoStatus=repoStatus;
menu();
if(PAGE==="wp02"){await wp02();return;}
if(PAGE==="publications"){await publicationIntelligence();return;}
var result=await Promise.all([load("atlas.json"),load("editorial_quality_audit.json"),load("wiki_links.json"),load("work_homes.json")]);
state.atlas=result[0];state.qa=result[1];state.links=result[2];state.homes=result[3];
if(PAGE==="works")works();
else if(PAGE==="homes")homes();
else if(PAGE==="artists")artist();
else if(PAGE==="genres")genres();
else if(PAGE==="themes")themes();
else if(PAGE==="words")words();
else if(PAGE==="figures")figures();
else if(PAGE==="quality")quality();
else home();
}catch(err){if(!document.getElementById("view"))menu();pane("view",title("Läsfel i analyssystemet.","Textarkivet finns fortfarande som källor på GitHub.")+'<div class="block"><p>'+esc(err.message)+'</p>'+a(url("wiki/Texts-Index.md"),"Öppna textregistret →")+'</div>')}
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",boot);else boot();
})();