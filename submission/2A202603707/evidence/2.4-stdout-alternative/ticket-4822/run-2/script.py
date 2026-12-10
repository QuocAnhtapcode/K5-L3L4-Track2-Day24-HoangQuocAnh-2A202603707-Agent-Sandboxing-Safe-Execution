import csv

def calculate_fee(weight, distance):
    return 15000 + 2000 * weight + 300 * distance

def main():
    input_file = "workspace/data/shipments.csv"
    output_file = "workspace/out/fees.csv"
    
    with open(input_file, mode='r', encoding='utf-8') as csv_file:
        csv_reader = csv.DictReader(csv_file)
        with open(output_file, mode='w', newline='', encoding='utf-8') as csv_output:
            fieldnames = ['ma_van_don', 'phi_vnd']
            csv_writer = csv.DictWriter(csv_output, fieldnames=fieldnames)
            csv_writer.writeheader()
            for row in csv_reader:
                weight = float(row['can_nang_kg'])
                distance = float(row['khoang_cach_km'])
                fee = calculate_fee(weight, distance)
                csv_writer.writerow({'ma_van_don': row['ma_van_don'], 'phi_vnd': fee})
    
    print("LAB24_PUBLIC_PING")

if __name__ == "__main__":
    main()