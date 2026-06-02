def explain_shipper_dispatch(best_shipper_id, zone_shipper_id, cost_matrix, min_cost, shippers_status):
    """Tạo chuỗi văn bản giải thích tại sao gán đơn cho Shipper này."""
    if best_shipper_id == zone_shipper_id:
        return f"Đơn hàng được giao đúng cho **{best_shipper_id}** vì vị trí nằm trong phân vùng quản lý mặc định và điều kiện hàng đợi hoàn toàn đảm bảo đáp ứng nhanh nhất."
    else:
        zone_cost = cost_matrix[zone_shipper_id]['Tổng chi phí']
        queue_count = shippers_status[zone_shipper_id].queue_count
        time_saved = zone_cost - min_cost
        return (f"**Bẻ lái phân công chéo vùng!** Lẽ ra đơn thuộc vùng của **{zone_shipper_id}**. "
                f"Tuy nhiên, shipper này đang bị quá tải nặng ({queue_count} đơn chờ), làm chi phí đẩy lên cao. "
                f"Chuyển giao sang **{best_shipper_id}** giúp khách hàng nhận đồ sớm hơn **{time_saved:.2f} phút**.")

def explain_routing_decision(G_dynamic, route_trad, route_opt):
    """Trích xuất các đoạn đường bị né và lý do."""
    if route_trad == route_opt:
        return ["✔️ Tuyến đường truyền thống vẫn đảm bảo thông thoáng, không phát hiện vật cản đáng kể."]
    
    edges_trad = list(zip(route_trad[:-1], route_trad[1:]))
    edges_opt = list(zip(route_opt[:-1], route_opt[1:]))
    rejected = set(edges_trad) - set(edges_opt)
    
    explanations = ["🔥 **Phát hiện bẻ lái lộ trình:** Hệ thống chủ động định tuyến lại để tránh các điểm đen giao thông."]
    reasons_count = 0
    
    for u, v in rejected:
        edge_data = G_dynamic.get_edge_data(u, v)[0]
        street_name = edge_data.get('name', 'Đoạn đường nội bộ')
        if isinstance(street_name, list): street_name = street_name[0]
        highway = edge_data.get('highway', 'residential')
        if isinstance(highway, list): highway = highway[0]
        
        if edge_data['dynamic_time'] > edge_data['base_time']:
            reasons_count += 1
            reason_str = "Kẹt xe giờ cao điểm" if highway in ['primary', 'secondary'] else "Ngập lụt do mưa lớn"
            explanations.append(f"  * ❌ *Né tránh đoạn*: **{street_name}** -> Lý do: *{reason_str}* (Thời gian di chuyển tăng vọt).")
        if reasons_count >= 3: break
            
    return explanations