import streamlit as st
from streamlit_folium import st_folium

from src.network import (
    load_network,
    nearest_node,
    network_statistics
)

from src.hospitals import (
    load_hospitals,
    eligible_hospitals
)

from src.routing import find_best_hospital
from src.simulation import apply_traffic
from src.visualization import create_map


st.set_page_config(
    page_title="Atlas Response Network",
    page_icon="🌐",
    layout="wide"
)


@st.cache_resource
def get_network():
    return load_network()


@st.cache_data
def get_hospitals():
    return load_hospitals()


st.title("ATLAS RESPONSE NETWORK")

st.caption(
    "Emergency Medical Routing & Network Analysis | v0.1"
)

st.divider()


with st.spinner("Loading road network..."):
    graph = get_network()

hospitals = get_hospitals()
stats = network_statistics(graph)


# Dashboard statistics

col1, col2, col3, col4 = st.columns(4)

col1.metric("Network Nodes", f"{stats['nodes']:,}")
col2.metric("Road Connections", f"{stats['edges']:,}")
col3.metric("Medical Facilities", len(hospitals))
col4.metric("Network Status", "Active")

st.divider()

if "emergency" not in st.session_state:
    st.session_state.emergency = (33.7850, -118.1800)

# Sidebar configuration

st.sidebar.header("Emergency Configuration")

st.sidebar.info(
    "Click anywhere on the map or drag the red "
    "emergency marker to select an incident location."
)

latitude, longitude = st.session_state.emergency

st.sidebar.caption(
    f"Incident Location: {latitude:.5f}, {longitude:.5f}"
)

specialty = st.sidebar.selectbox(
    "Required Medical Service",
    [
        "General",
        "Trauma",
        "Cardiology",
        "Neurology",
        "Pediatrics"
    ]
)

traffic = st.sidebar.slider(
    "Traffic Multiplier",
    min_value=1.0,
    max_value=3.0,
    value=1.0,
    step=0.1
)

st.sidebar.divider()

st.sidebar.caption("Routing Algorithm")
st.sidebar.write("Dijkstra's Shortest Path")

st.sidebar.write(
    "Current emergency:",
    st.session_state.emergency
)

calculate = st.sidebar.button(
    "Calculate Route",
    type="primary",
    use_container_width=True
)


# Route calculation

if "result" not in st.session_state:
    st.session_state.result = None

if "emergency" not in st.session_state:
    st.session_state.emergency = None

if "traffic" not in st.session_state:
    st.session_state.traffic = 1.0

if calculate:
    with st.spinner("Calculating optimal route..."):
        modified_graph = apply_traffic(graph, traffic)

        latitude, longitude = st.session_state.emergency

        start = nearest_node(
            modified_graph,
            latitude,
            longitude
        )

        candidates = eligible_hospitals(
            hospitals,
            specialty
        )

        st.session_state.result = find_best_hospital(
            modified_graph,
            start,
            candidates
        )

        st.session_state.traffic = traffic


result = st.session_state.result

display_graph = apply_traffic(
    graph,
    st.session_state.traffic
)


# Main dashboard

map_column, info_column = st.columns([3, 1])

with map_column:
    st.subheader("Emergency Routing Map")

    map_view = create_map(
        display_graph,
        hospitals,
        emergency=st.session_state.emergency,
        route=result
    )

    map_data = st_folium(
        map_view,
        height=550,
        use_container_width=True,
        key="atlas_map",
        returned_objects=["last_clicked"]
    )

    if map_data.get("last_clicked"):
        clicked = map_data["last_clicked"]

        new_location = (
            clicked["lat"],
            clicked["lng"]
        )

        if new_location != st.session_state.get("last_map_click"):
            st.session_state.last_map_click = new_location
            st.session_state.emergency = new_location
            st.session_state.result = None

            st.rerun()


with info_column:
    st.subheader("Route Analysis")

    if result:
        hospital = result["hospital"]

        st.success("Optimal route found")

        st.markdown("**Recommended Hospital**")
        st.write(hospital["name"])

        st.metric(
            "Estimated Travel Time",
            f"{result['travel_time']:.1f} min"
        )

        st.metric(
            "Travel Distance",
            f"{result['distance']:.2f} km"
        )

        st.metric(
            "Simulated Available Beds",
            hospital["capacity"]
        )

        st.markdown("**Medical Services**")

        for service in hospital["specialties"]:
            st.write(f"• {service}")

        st.metric(
            "Route Nodes",
            len(result["path"])
        )

    elif st.session_state.emergency is not None:
        st.error("No eligible hospital is reachable.")

    else:
        st.info(
            "Configure an emergency in the sidebar "
            "and calculate a route."
        )


# Hospital overview

st.divider()
st.subheader("Medical Facility Overview")

st.dataframe(
    [
        {
            "Hospital": hospital["name"],
            "Medical Services": ", ".join(
                hospital["specialties"]
            ),
            "Available Beds": hospital["capacity"],
            "Status": (
                "Available"
                if hospital["capacity"] > 0
                else "At Capacity"
            )
        }
        for hospital in hospitals
    ],
    use_container_width=True,
    hide_index=True
)

st.divider()

st.caption(
    "Atlas Response Network | CECS 427 Dynamic Networks | "
    "Educational simulation. Not for real emergency dispatch."
)