(function(){
 var scenes=[].slice.call(document.querySelectorAll('.scene')).map(function(e){return {e:e,s:+e.dataset.start,d:+e.dataset.duration}});
 var total=Math.max.apply(null,scenes.map(function(c){return c.s+c.d}));
 var frags=[].slice.call(document.querySelectorAll('.frag')).map(function(e){return {e:e,t:+e.dataset.show}});
 function set(t){scenes.forEach(function(c){c.e.classList.toggle('on',t>=c.s&&t<c.s+c.d)});frags.forEach(function(f){f.e.classList.toggle('shown',t>=f.t-0.001)})}
 window.__hfSetTime=set;
 var tl=gsap.timeline({paused:true,onUpdate:function(){set(tl.time())}});tl.to({v:0},{v:1,duration:total,ease:'none'},0);
 window.__timelines=window.__timelines||{};window.__timelines[scenes[0].e.id]=tl;set(0);
 var man=scenes.map(function(c){return {id:c.e.id,start:c.s,duration:c.d,label:c.e.dataset.label}});
 function post(){parent.postMessage({source:'hf-preview',type:'timeline',durationInFrames:total*30,scenes:man},'*')}
 if(document.readyState==='complete')setTimeout(post,300);else window.addEventListener('load',function(){setTimeout(post,300)});
})();
