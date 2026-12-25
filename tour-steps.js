// The tour of "Barič": one step per control, in the order a reader meets them.
// Engine: tour.js (shared with the other apps). Each step sets its own scene
// through window.APP, so Back and Next work in any order.
(function(){
'use strict';

var STEPS = [
  {at:'#map', say:'The Prva Iskra plant at Barič, 25 km from Belgrade. The red circle grows with the people killed in its explosions; the gray shapes are its buildings and the village around it.',
    act:function(){ APP.tab('legendPane'); APP.tab('tabNow'); APP.step('b2006'); }},
  {at:'#play', say:'Play runs the story from 1938, one step per event: explosions, warnings, the 1999 bombing, and where munitions went.'},
  {at:'#speed', say:'Change the playback speed: 1, 2, 4 or half speed.', click:true},
  {at:'#back', say:'Step back or forward one event at a time. Paused, a step shows its lines complete.'},
  {at:'#caption', say:'The step on show, with its date.'},
  {at:'#chart', say:'The years. Red bars hang down: people killed each year. Hollow bars: a deadly blast whose toll was not reported. Above the line, a mark per event: triangles are warnings, the diamond NATO\'s strikes. The white line is the running total. Click a year to go there.'},
  {at:'#stats', say:'Running totals to the step on show. A gold dot marks a number this step changed.'},
  {at:'#card', say:'What happened, in plain words, with every source linked. Claims are attributed to who made them.'},
  {at:'#map', say:'Lines follow Serbian munitions toward wars, as sources report them. Color is the war. Solid is on the record, dashed is investigative reporting, dotted is alleged or unsourced. Here: Serbian arms toward seven wars, war by war.',
    act:function(){ APP.step('wars'); }},
  {at:'#map', say:'Earlier steps\' lines turn gray and thin, so the current one stands out. Point at any line to light up its step; click it to keep the details.',
    act:function(){ APP.step('wars'); }},
  {at:'#tabDet', say:'Details shows everything about what you point at or click: here, every step that drew lines toward the same war.',
    act:function(){ APP.flow('wars'); }},
  {at:'#key', say:'The legend is the layer list. Tap a kind of evidence or a destination to hide it.',
    act:function(){ APP.reset(); APP.tab('legendPane'); }},
  {at:'#tools', say:'Follow keeps the camera on the story; turn it off to move the map yourself. My location shows where you are.'},
  {at:'#nav', say:'Turn, tilt and zoom. Hold a button to keep going. The arrow keys pan; Shift and the arrows turn and tilt; + and - zoom.'},
  {at:'.dock-tab', say:'Hide either side panel with its tab to give the map more room.'},
  {at:'#aboutBtn', say:'Where every number comes from, and what is missing.'}
];

function start(){ document.getElementById('intro').style.display = 'none'; Tour.start(STEPS, {seen:'baric-tour-seen', done:function(){ APP.reset(); setTimeout(function(){ if(window.innerWidth <= 700){ APP.phoneDemo(); } else { dock.demo(function(){}); } }, 1500); }}); }   // then the panels: how to resize them (phones: scroll and drag)
['tourBtn', 'introTour', 'tourTop'].forEach(function(id){ document.getElementById(id).addEventListener('click', start); });
})();
