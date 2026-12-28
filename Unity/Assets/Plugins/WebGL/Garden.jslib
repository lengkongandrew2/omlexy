mergeInto(LibraryManager.library,{
 GardenReady:function(){if(window.gardenReady)window.gardenReady()},
 GardenFailed:function(m){if(window.gardenFailed)window.gardenFailed(UTF8ToString(m))},
 GardenLabels:function(m){if(window.gardenLabels)window.gardenLabels(UTF8ToString(m))}
});
