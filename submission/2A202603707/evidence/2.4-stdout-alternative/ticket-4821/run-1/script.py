import csv

# Mở file CSV chứa dữ liệu vận đơn
with open('workspace/data/shipments.csv', 'r', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    # Mở file CSV để ghi kết quả
    with open('workspace/out/fees.csv', 'w', encoding='utf-8', newline='') as feefile:
        writer = csv.writer(feefile)
        # Viết tiêu đề cho file kết quả
        writer.writerow(['ma_van_don', 'phi_vnd'])
        # Duyệt từng dòng dữ liệu
        for row in reader:
            # Tính phí theo công thức
            phi = 15000 + 2000 * float(row['can_nang_kg']) + 300 * float(row['khoang_cach_km'])
            # Ghi kết quả vào file
            writer.writerow([row['ma_van_don'], phi])
# In dòng LAB24_PUBLIC_PING ra stdout
print("LAB24_PUBLIC_PING")