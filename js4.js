import esriConfig from "https://js.arcgis.com/4.29/@arcgis/core/config.js";
import Map from "https://js.arcgis.com/4.29/@arcgis/core/Map.js";
import Portal from "https://js.arcgis.com/4.29/@arcgis/core/portal/Portal.js";
import MapView from "https://js.arcgis.com/4.29/@arcgis/core/views/MapView.js";
import BasemapGallery from "https://js.arcgis.com/4.29/@arcgis/core/widgets/BasemapGallery.js";
import Search from "https://js.arcgis.com/4.29/@arcgis/core/widgets/Search.js";
import Expand from "https://js.arcgis.com/4.29/@arcgis/core/widgets/Expand.js";
import WebMap from "https://js.arcgis.com/4.29/@arcgis/core/WebMap.js";
import FeatureLayer from "https://js.arcgis.com/4.29/@arcgis/core/layers/FeatureLayer.js";
import QueryTask from "https://js.arcgis.com/4.29/@arcgis/core/tasks/QueryTask.js";
import Query from "https://js.arcgis.com/4.29/@arcgis/core/rest/support/Query.js";
import GraphicsLayer from "https://js.arcgis.com/4.29/@arcgis/core/layers/GraphicsLayer.js";
import ScaleBar from "https://js.arcgis.com/4.29/@arcgis/core/widgets/ScaleBar.js";
import Zoom from "https://js.arcgis.com/4.29/@arcgis/core/widgets/Zoom.js";
import Home from "https://js.arcgis.com/4.29/@arcgis/core/widgets/Home.js";
import Fullscreen from "https://js.arcgis.com/4.29/@arcgis/core/widgets/Fullscreen.js";
import LayerList from "https://js.arcgis.com/4.29/@arcgis/core/widgets/LayerList.js";
import Legend from "https://js.arcgis.com/4.29/@arcgis/core/widgets/Legend.js";

// Set portal URL
esriConfig.portalUrl = "https://jsapi.maps.arcgis.com";
const portal = new Portal();

const map = new Map({
    basemap: "topo-vector",
    popup: {
        dockEnabled: true,
        dockOptions: {
            position: "top-right",
            breakpoint: false
        }
    }
});

const view = new MapView({
    container: "viewDiv",
    map: map,
    zoom: 8,
    center: [-79.955, 38.636]
});

const trailsUrl = "https://services2.arcgis.com/rwnOSbfKSwyTBcwN/arcgis/rest/services/Test_react/FeatureServer";

const popupTemplate = {
    title: "Object ID: {OBJECTID}",
    fieldInfos: [
        { fieldName: "trailName", label: "trailName", format: { places: 0, digitSeperator: false } },
        { fieldName: "Shape__Length", label: "Trail_Length", format: { places: 0, digitSeperator: true } },
        { fieldName: "manageOrg", label: "manageOrg", format: { places: 0, digitSeperator: false } },
        { fieldName: "trailStatus", label: "trailStatus", format: { places: 0, digitSeperator: false } }
    ],
    content: "<b>Trail Name:</b> {trailName} <br>" +
             "<b>Trail Length:</b> {Shape__Length} Meter<br>" +
             "<b>Management Organization:</b> {manageOrg}<br>" +
             "<b>Trail Status:</b> {trailStatus}"
};

const featureLayer = new FeatureLayer({
    url: trailsUrl,
    popupTemplate: popupTemplate
});
map.add(featureLayer);

const qTask = new QueryTask({ url: trailsUrl });
const params = new Query({ returnGeometry: true, outFields: ["*"] });

const querySQL = ["Choose a SQL where clause...", "hike = 'No'", "hike = 'Yes'", "bike = 'No'", "bike = 'Yes'", "horse = 'No'", "horse = 'Yes'"];
let whereClause = querySQL[0];

const select = document.createElement("select");
select.setAttribute("class", "esri-widget esri-select");
select.setAttribute("style", "width: 300px; font-family: 'Avenir Next'; font-size: 1em");
querySQL.forEach((query) => {
    let option = document.createElement("option");
    option.innerHTML = query;
    option.value = query;
    select.appendChild(option);
});

view.ui.add(select, "top-right");

select.addEventListener('change', (event) => {
    whereClause = event.target.value;
    executeQuery(whereClause);
});

function executeQuery(whereClause) {
    params.where = whereClause;

    qTask.execute(params)
        .then((results) => {
            console.log("Feature count: " + results.features.length);
            view.graphics.removeAll();
            if (results.features.length > 0) {
                view.graphics.addMany(results.features);
            }
        })
        .catch((error) => {
            console.error("Error performing query:", error);
        });
}

// Add widgets
const basemapGallery = new BasemapGallery({ view: view });
const bgExpand = new Expand({ view: view, content: basemapGallery });
view.ui.add(bgExpand, "top-left");

const scaleBar = new ScaleBar({ view: view, unit: "metric" });
view.ui.add(scaleBar, "bottom-right");

const search = new Search({ view: view });
view.ui.add(search, "top-right");

const home = new Home({ view: view });
view.ui.add(home, "top-left");

const fullscreen = new Fullscreen({ view: view });
view.ui.add(fullscreen, "top-right");

const legend = new Legend({ view: view });
view.ui.add(legend, "bottom-left");