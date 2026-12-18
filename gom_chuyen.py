"""Gom chuyến đi Xanh SM theo quận cho bảng điều phối khung giờ cao điểm."""


def group_by_district(trips, districts):
    # trips: list các cặp (mã chuyến, quận đón khách); districts: list quận cần hiển thị.
    # Khởi tạo dict comprehension để mỗi quận có một list rỗng riêng biệt, giữ nguyên thứ tự districts.
    groups = {district: [] for district in districts}
    for code, district in trips:
        if district in groups:  # Tra cứu khóa trên dict mất O(1) trung bình
            groups[district].append(code)
        else:
            # setdefault tạo list mới cho "Khác" ở lần gặp đầu tiên và nối thêm ở các lần sau
            groups.setdefault("Khác", []).append(code)
    return groups


def busiest(groups):
    # Quận có nhiều chuyến nhất; bằng nhau thì lấy quận đứng trước. groups rỗng thì trả None.
    if not groups:
        return None
    best_district = None
    best_count = -1
    for district, codes in groups.items():
        # Dùng '>' để chỉ cập nhật khi nhiều hơn hẳn, giữ quận đứng trước nếu bằng nhau
        if len(codes) > best_count:
            best_count = len(codes)
            best_district = district
    return best_district


if __name__ == "__main__":
    trips = [("CX101", "Ba Đình"), ("CX102", "Cầu Giấy"), ("CX103", "Ba Đình"), ("CX104", "Long Biên"),
             ("CX105", "Cầu Giấy"), ("CX106", "Ba Đình"), ("CX107", "Gia Lâm")]
    groups = group_by_district(trips, ["Ba Đình", "Cầu Giấy", "Hai Bà Trưng"])
    for district in groups:
        print(district, "->", groups[district])
    print("Đông nhất:", busiest(groups))
