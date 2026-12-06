import os
import folium
import osmnx as ox
from folium.plugins import Draw

from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

CARTO_API_KEY = os.getenv("CARTO_API_KEY")

import folium
import osmnx as ox

from folium.elements import JSCSSMixin
from folium import MacroElement
from branca.element import Template

class EmergencyDragHandler(MacroElement):
    def __init__(self, marker):
        super().__init__()

        self._name = "EmergencyDragHandler"
        self.marker = marker

        self._template = Template("""
            {% macro script(this, kwargs) %}
                {{ this.marker.get_name() }}.on(
                    'dragend',
                    function(e) {
                        var position = e.target.getLatLng();

                        {{ this._parent.get_name() }}.fire(
                            'click',
                            {
                                latlng: position
                            }
                        );
                    }
                );
            {% endmacro %}
        """)

def create_map(graph, hospitals, emergency=None, route=None):
    map_view = folium.Map(
        location=[33.7850, -118.1800],
        zoom_start=13,
        tiles=None
    )

    if CARTO_API_KEY:
        folium.TileLayer(
            tiles=(
                "https://basemaps.cartocdn.com/"
                "rastertiles/dark_all/{z}/{x}/{y}.png"
                f"?key={CARTO_API_KEY}"
            ),
            attr="© OpenStreetMap contributors, © CARTO",
            name="CARTO Dark Matter",
            max_zoom=20
        ).add_to(map_view)
    else:
        folium.TileLayer("OpenStreetMap").add_to(map_view)

    for hospital in hospitals:
        specialties = ", ".join(hospital["specialties"])

        popup = (
            f"<b>{hospital['name']}</b><br>"
            f"Services: {specialties}<br>"
            f"Simulated capacity: {hospital['capacity']}"
        )

        folium.Marker(
            location=[
                hospital["latitude"],
                hospital["longitude"]
            ],
            popup=popup,
            tooltip=hospital["name"],
            icon=folium.Icon(
                color="green" if hospital["capacity"] > 0 else "red",
                icon="plus",
                prefix="fa"
            )
        ).add_to(map_view)

    if emergency:
        marker = folium.Marker(
            location=emergency,
            tooltip="Drag to reposition emergency",
            draggable=True,
            icon=folium.Icon(
                color="red",
                icon="ambulance",
                prefix="fa"
            )
        )

        marker.add_to(map_view)

        EmergencyDragHandler(marker).add_to(map_view)

    if route and len(route["path"]) > 1:
        route_edges = ox.routing.route_to_gdf(
            graph,
            route["path"],
            weight="travel_time"
        )

        folium.GeoJson(
            route_edges.geometry.to_json(),
            style_function=lambda feature: {
                "color": "#38BDF8",
                "weight": 6,
                "opacity": 0.9
            },
            tooltip="Optimal emergency route"
        ).add_to(map_view)

    Draw(
        export=False,
        position="topleft",
        draw_options={
            "polyline": False,
            "polygon": False,
            "rectangle": False,
            "circle": False,
            "circlemarker": False,
            "marker": True
        },
        edit_options={
            "edit": True,
            "remove": True
        }
    ).add_to(map_view)

    return map_view