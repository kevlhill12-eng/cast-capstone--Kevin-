import csv
import datetime
from collections import defaultdict

def mission_summary(rows):
    laps = set()
    waypoints = set()
    sensor_types = set()
    for row in rows:
        laps.add(row['lap'])
        waypoints.add(row['waypoint'])
        sensor_types.add(row['sensor_id'])
    print(f"Unique Laps: {len(laps)}")
    print(f"Unique Waypoints Visited: {len(waypoints)}")
    print(f"Total Sensor Readings: {len(rows)}")
    print(f"Unique Sensor Types: {len(sensor_types)}")
    return len(laps), len(waypoints), len(rows), len(sensor_types)

def find_faults(rows):
    faulty_rows = []
    for row in rows:
        if row['status'] != 'OK':
            faulty_rows.append(row)
    return faulty_rows

def sensor_averages(rows):
    sensor_data = defaultdict(list)
    for row in rows:
        sensor_data[row['sensor_id']].append(float(row['value']))
    averages = []
    for sensor, values in sensor_data.items():
        avg = sum(values) / len(values)
        averages.append((sensor, round(avg, 2)))
    averages.sort(key=lambda item: item[1], reverse=True)
    return averages

def write_report(total_rows, summary, faults, averages):
    with open("/workspace/mission_report.txt", "w") as f:
        f.write("MISSION REPORT\n")
        f.write(f"Report Generated: {datetime.datetime.now().strftime('%Y-%m-%D %H:%M:%S')}\n\n")
        f.write("Data Loading:\n")
        f.write(f"Total Rows Loaded: {total_rows}\n\n")
        f.write("Mission Summary:\n")
        f.write(f"Unique Laps: {summary[0]}\n")
        f.write(f"Unique Waypoints: {summary[1]}\n")
        f.write(f"Total Sensor Readings: {summary[2]}\n")
        f.write(f"Unique Sensor Types: {summary[3]}\n\n")
        f.write("Fault Log:\n")
        for fault in faults:
            f.write(f"[{fault['timestamp']}] {fault['sensor_id']} status: {fault['status']} (Value: {fault['value']})\n")
        f.write(f"Total Faults Found: {len(faults)}\n\n")
        f.write("Per-Sensor Averages:\n")
        for sensor, avg in averages:
            f.write(f"{sensor}: {avg}\n")

def main():
    try:
        patrol_list = []
        with open("/workspace/spot_patrol_data.csv", "r") as spot_data:
            reader = csv.DictReader(spot_data)
            for row in reader:
                patrol_list.append(row)
        print(f"Total Rows Loaded: {len(patrol_list)}")
        
        summary = mission_summary(patrol_list)
        all_faults = find_faults(patrol_list)
        avgs = sensor_averages(patrol_list)
        
        for sensor, avg in avgs:
            print(f"{sensor}: {avg}")
           
        with open("/workspace/day4_faults.csv", "w") as fault_file:
            fault_file.write("timestamp,sensor_id,status,value\n")
            for fault in all_faults:
                line = f"{fault['timestamp']},{fault['sensor_id']},{fault['status']},{fault['value']}\n"
                fault_file.write(line)
        print(f"logged {len(all_faults)} faults.")
        
        write_report(len(patrol_list), summary, all_faults, avgs)
        
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()