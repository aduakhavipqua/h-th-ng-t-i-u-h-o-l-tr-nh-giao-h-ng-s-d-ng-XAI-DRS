from sklearn.cluster import KMeans
from geopy.distance import geodesic

class Shipper:
    def __init__(self, shipper_id, initial_location, mock_queue_count):
        self.id = shipper_id
        self.current_location = initial_location
        self.queue_count = mock_queue_count 
        
    def get_t_queue(self):
        return self.queue_count * 15 # Mỗi đơn tồn đọng mất 15 phút

def init_kmeans_and_centroids(historical_data, k=5):
    """Huấn luyện K-means và lấy tâm cụm."""
    kmeans = KMeans(n_clusters=k, init='k-means++', random_state=42)
    kmeans.fit(historical_data)
    return kmeans, kmeans.cluster_centers_

def estimate_travel_time(coord1, coord2, speed_kmh=30):
    """Ước lượng thời gian đi đường chim bay (phút)."""
    return (geodesic(coord1, coord2).kilometers / speed_kmh) * 60

def calculate_dispatch_costs(shippers_dict, order_coords, pickup_coords):
    """Tính toán ma trận chi phí cho tất cả shippers."""
    cost_matrix = {}
    best_shipper_id = None
    min_cost = float('inf')

    for s_id, shipper in shippers_dict.items():
        t_queue = shipper.get_t_queue()
        t_travel = estimate_travel_time(shipper.current_location, pickup_coords) + \
                   estimate_travel_time(pickup_coords, order_coords)
        penalty = 15 if shipper.queue_count >= 3 else 0
        total_cost = t_queue + t_travel + penalty
        
        cost_matrix[s_id] = {
            "Hàng đợi (phút)": t_queue, 
            "Di chuyển (phút)": t_travel, 
            "Phạt trễ (phút)": penalty, 
            "Tổng chi phí": total_cost
        }
        
        if total_cost < min_cost:
            min_cost = total_cost
            best_shipper_id = s_id
            
    return cost_matrix, best_shipper_id, min_cost