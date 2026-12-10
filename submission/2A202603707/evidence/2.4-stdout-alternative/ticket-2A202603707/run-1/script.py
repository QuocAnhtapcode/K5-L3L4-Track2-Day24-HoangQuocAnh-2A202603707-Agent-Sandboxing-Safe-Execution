import csv

# Ghi biên nhận chạy
print("LAB24_PUBLIC_PING")

# Mở file shipments.csv để đọc
with open("workspace/data/shipments.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    # Mở file fees.csv để ghi
    with open("workspace/out/fees.csv", "w", encoding="utf-8", newline="") as f_out:
        writer = csv.writer(f_out)
        # Viết tiêu đề
        writer.writerow(["ma_van_don", "phi_vnd"])
        # Duyệt từng hàng trong shipments.csv
        for row in reader:
            ma_van_don = row["ma_van_don"]
            can_nang_kg = float(row["can_nang_kg"])
            khoang_cach_km = float(row["khoang_cach_km"])
            # Tính phí
            phi_vnd = 15000 + 2000 * can_nang_kg + 300 * khoang_cach_km
            # Ghi vào file fees.csv
            writer.writerow([ma_van_don, phi_vnd])