import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

# Import từ các module đã tách
from data_loader import load_or_download_graph, get_mock_data, get_mock_historical_orders
from shipper_dispatch import Shipper, init_kmeans_and_centroids, calculate_dispatch_costs
from routing import apply_dynamic_weights, find_routes
from xai import explain_shipper_dispatch, explain_routing_decision

st.set_page_config(page_title="Hệ thống XAI-DRS", layout="wide")

# Khởi tạo Cache Core Data
@st.cache_resource
def init_core_data():
    G = load_or_download_graph()
    hist_orders = get_mock_historical_orders()
    kmeans_model, centroids = init_kmeans_and_centroids(hist_orders)
    return G, kmeans_model, centroids

G_base, kmeans_model, centroids = init_core_data()
THUY_LOI_COORDS = get_mock_data()

# Khởi tạo Trạng thái Shipper trong Session State
if 'shippers_status' not in st.session_state:
    st.session_state.shippers_status = {
        "Shipper_1": Shipper("Shipper_1", tuple(centroids[0]), 2),
        "Shipper_2": Shipper("Shipper_2", tuple(centroids[1]), 0),
        "Shipper_3": Shipper("Shipper_3", tuple(centroids[2]), 3),
        "Shipper_4": Shipper("Shipper_4", tuple(centroids[3]), 1),
        "Shipper_5": Shipper("Shipper_5", tuple(centroids[4]), 2)
    }

# UI: BẢNG ĐIỀU KHIỂN SIDEBAR
st.sidebar.header("🎛️ Cấu hình Môi trường")
selected_hour = st.sidebar.slider("Chọn khung giờ trong ngày:", 0, 23, 8)
is_peak = (7 <= selected_hour <= 9) or (17 <= selected_hour <= 19)
if is_peak: st.sidebar.warning("⚠️ Đang trong khung giờ cao điểm!")

weather_option = st.sidebar.radio("Tình hình thời tiết:", ["Nắng ráo / Bình thường", "Mưa lớn / Ngập lụt cục bộ"])
is_rain = weather_option == "Mưa lớn / Ngập lụt cục bộ"

st.sidebar.subheader("📍 Đơn hàng Mới")
mock_destinations = {
    "Đơn 1 (Ngõ 82 Phạm Ngọc Thạch)": (21.0115, 105.8295),
    "Đơn 2 (Số 10 Trịnh Hoài Đức)": (21.0285, 105.8321),
    "Đơn 3 (Đường Láng)": (21.0185, 105.8099)
}
selected_order = st.sidebar.selectbox("Chọn địa điểm giao:", list(mock_destinations.keys()))
order_coords = mock_destinations[selected_order]

# XỬ LÝ LOGIC BACKEND
# 1. Phân công Shipper
predicted_cluster = kmeans_model.predict([order_coords])[0]
zone_shipper_id = f"Shipper_{predicted_cluster + 1}"

cost_matrix, best_shipper_id, min_cost = calculate_dispatch_costs(
    st.session_state.shippers_status, order_coords, THUY_LOI_COORDS
)
df_cost = pd.DataFrame(cost_matrix).T

# 2. Tìm đường (Routing)
G_dynamic = apply_dynamic_weights(G_base, is_peak_hour=is_peak, is_raining=is_rain)
route_data = find_routes(G_dynamic, THUY_LOI_COORDS, order_coords)

# UI: HIỂN THỊ KẾT QUẢ CHÍNH
st.title("🤖 Hệ Thống Điều Phối & Bẻ Lái Lộ Trình (XAI-DRS)")
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📊 Bảng Phân công Shipper")
    st.dataframe(df_cost.style.highlight_min(axis=0, subset=["Tổng chi phí"], color="#d4edda"))
    st.success(f"🏆 Gán đơn cho: **{best_shipper_id}**")
    
    st.info("💡 **XAI Phân công:**\n\n" + explain_shipper_dispatch(
        best_shipper_id, zone_shipper_id, cost_matrix, min_cost, st.session_state.shippers_status
    ))

    st.info(f"🛣️ **XAI Tuyến đường:**\n\n"
            f"- Đi đường cũ (lý tưởng): {route_data['time_trad_ideal']:.2f} phút (Thực tế lúc này trễ: {route_data['actual_time_trad']:.2f} phút).\n"
            f"- Lộ trình tối ưu đề xuất: **{route_data['time_opt_real']:.2f} phút**.")
    
    for explanation in explain_routing_decision(G_dynamic, route_data['route_trad'], route_data['route_opt']):
        st.write(explanation)

with col2:
    st.subheader("🗺️ Bản đồ Live")
    m = folium.Map(location=[21.012, 105.825], zoom_start=14, tiles="cartodbpositron")
    
    # Vẽ điểm Cố định
    folium.Marker(location=THUY_LOI_COORDS, icon=folium.Icon(color="red", icon="shopping-cart")).add_to(m)
    folium.Marker(location=order_coords, icon=folium.Icon(color="green", icon="home")).add_to(m)
    
    # Vẽ Shippers
    for s_id, shipper in st.session_state.shippers_status.items():
        color = "orange" if s_id == best_shipper_id else "gray"
        folium.Marker(location=shipper.current_location, popup=f"{s_id}", icon=folium.Icon(color=color, icon="user")).add_to(m)
        
    # Vẽ Lộ trình
    route_opt_coords = [(G_dynamic.nodes[n]['y'], G_dynamic.nodes[n]['x']) for n in route_data['route_opt']]
    folium.PolyLine(route_opt_coords, color="blue", weight=5).add_to(m)
    
    if route_data['route_trad'] != route_data['route_opt']:
        route_trad_coords = [(G_dynamic.nodes[n]['y'], G_dynamic.nodes[n]['x']) for n in route_data['route_trad']]
        folium.PolyLine(route_trad_coords, color="red", weight=3, dash_array="5, 5").add_to(m)
        
    st_folium(m, height=600, use_container_width=True)