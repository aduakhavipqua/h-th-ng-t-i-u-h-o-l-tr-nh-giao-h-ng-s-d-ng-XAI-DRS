import os
import osmnx as ox
import numpy as np

def load_or_download_graph(place_name="Đống Đa, Hà Nội, Việt Nam", filename="dong_da.graphml"):
    """Tải dữ liệu mạng lưới đường bộ và lưu offline."""
    if os.path.exists(filename):
        return ox.load_graphml(filename)
    else:
        G = ox.graph_from_place(place_name, network_type='drive')
        ox.save_graphml(G, filename)
        return G

def get_mock_data():
    """Lấy dữ liệu điểm lấy hàng mặc định."""
    thuy_loi_coords = (21.0074, 105.8246)
    return thuy_loi_coords

def get_mock_historical_orders():
    """Tạo 50 đơn hàng ngẫu nhiên để train K-means."""
    np.random.seed(42)
    return np.random.uniform(low=[21.000, 105.810], high=[21.025, 105.835], size=(50, 2))