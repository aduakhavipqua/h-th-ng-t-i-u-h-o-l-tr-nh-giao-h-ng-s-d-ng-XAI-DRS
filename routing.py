import osmnx as ox
import networkx as nx

def apply_dynamic_weights(G, is_peak_hour, is_raining):
    """Tiêm trọng số kẹt xe/ngập lụt vào đồ thị."""
    G_weighted = G.copy()
    for u, v, k, data in G_weighted.edges(data=True, keys=True):
        length_meters = data.get('length', 100)
        highway_type = data.get('highway', 'residential')
        if isinstance(highway_type, list): highway_type = highway_type[0]
        
        max_speed = 50 if highway_type == 'primary' else (40 if highway_type == 'secondary' else 30)
        base_time = (length_meters / 1000.0) / max_speed * 60.0
        data['base_time'] = base_time
        
        weight_factor = 1.0
        if is_peak_hour and (highway_type in ['primary', 'secondary']):
            weight_factor *= 2.5
        if is_raining and (highway_type in ['residential', 'tertiary']):
            weight_factor *= 3.0
            
        data['dynamic_time'] = base_time * weight_factor
    return G_weighted

def find_routes(G_dynamic, source_coords, target_coords):
    """So sánh và trả về tuyến đường truyền thống vs tối ưu."""
    source_node = ox.distance.nearest_nodes(G_dynamic, X=source_coords[1], Y=source_coords[0])
    target_node = ox.distance.nearest_nodes(G_dynamic, X=target_coords[1], Y=target_coords[0])

    # Tuyến truyền thống (ngắn nhất theo lý thuyết)
    route_trad = nx.shortest_path(G_dynamic, source=source_node, target=target_node, weight='base_time')
    time_trad_ideal = nx.shortest_path_length(G_dynamic, source=source_node, target=target_node, weight='base_time')
    actual_time_trad = nx.shortest_path_length(G_dynamic, source=source_node, target=target_node, weight='dynamic_time')

    # Tuyến tối ưu (đã né vật cản)
    route_opt = nx.shortest_path(G_dynamic, source=source_node, target=target_node, weight='dynamic_time')
    time_opt_real = nx.shortest_path_length(G_dynamic, source=source_node, target=target_node, weight='dynamic_time')

    return {
        "route_trad": route_trad,
        "time_trad_ideal": time_trad_ideal,
        "actual_time_trad": actual_time_trad,
        "route_opt": route_opt,
        "time_opt_real": time_opt_real
    }