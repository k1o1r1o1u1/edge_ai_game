import serial
import time
import csv
from pathlib import Path
PORT = "COM5"
BAUD_RATE = 115200
RECORD_SECONDS = 2
SAVE_DIR = Path(__file__).resolve().parent / "dataset"
SAVE_DIR.mkdir(parents=True, exist_ok=True)
LABELS = [
    "punch",
    "dodge",
    "block",
    "special",
    "idle"
]
def main():
    print()
    print("========================================")
    print("      AI BOSS FIGHT - DATA COLLECTION")
    print("========================================")
    print("\nAvailable gestures:")
    for label in LABELS:
        print(label.upper())
    label = input("\nEnter gesture label: ").strip().lower()
    if label not in LABELS:
        print("\nInvalid label.")
        print("Please enter one of:")
        print("punch, dodge, block, special, idle")
        return
    print("\n----------------------------------------")
    print(f"Selected gesture: {label.upper()}")
    print("----------------------------------------")
    print("\nCheck before recording:")
    print("1. ESP32 is connected to USB.")
    print("2. Arduino Serial Monitor is CLOSED.")
    print("3. MPU6050 is connected correctly.")
    print("4. Sensor is held securely.")
    print("5. Perform the movement naturally.")
    if label == "punch":
        print("\nPUNCH recording:")
        print("- Hold the sensor on your hand/wrist.")
        print("- Perform a clear punching movement.")
        print("- Use your normal punch direction.")
        print("- Return to the starting position after the punch.")
        print("- Do not continuously move the sensor.")
        print("- Slight variations between samples are good.")
    elif label == "dodge":
        print("\nDODGE recording:")
        print("- Hold the sensor on your hand/wrist.")
        print("- Perform your normal dodge/avoidance movement.")
        print("- Move clearly to the side or away.")
        print("- Return to the starting position.")
        print("- Do not perform a punching movement.")
        print("- Slight variations between samples are good.")
    elif label == "block":
        print("\nBLOCK recording:")
        print("- Hold the sensor on your hand/wrist.")
        print("- Perform your normal blocking movement.")
        print("- Move your hand into the blocking position.")
        print("- Return to the starting position.")
        print("- Keep the movement clearly different from a punch.")
        print("- Slight variations between samples are good.")
    elif label == "special":
        print("\nSPECIAL recording:")
        print("- Hold the sensor on your hand/wrist.")
        print("- Perform your special attack movement.")
        print("- Use the same general special-move pattern.")
        print("- Make the movement clearly different from PUNCH.")
        print("- Return to the starting position.")
        print("- Slight variations between samples are good.")
    elif label == "idle":
        print("\nIDLE recording:")
        print("- Place the sensor completely still.")
        print("- Keep it on a table or stable surface.")
        print("- Do not move the sensor during recording.")
        print("- Do not touch the sensor.")
        print("- Keep the sensor orientation reasonably consistent.")
    input("\nPress ENTER when ready to record...")
    try:
        print("\nConnecting to ESP32...")
        with serial.Serial(
            PORT,
            BAUD_RATE,
            timeout=1
        ) as ser:
            time.sleep(2)
            ser.reset_input_buffer()
            rows = []
            start_time = time.time()
            print()
            print(f"Recording {label.upper()}...")
            print(f"Duration: {RECORD_SECONDS} seconds")
            print("----------------------------------------")
            while time.time() - start_time < RECORD_SECONDS:
                line = ser.readline().decode(
                    "utf-8",
                    errors="ignore"
                ).strip()
                if not line:
                    continue
                parts = line.split(",")
                if len(parts) != 6:
                    continue
                try:
                    values = [
                        float(value)
                        for value in parts
                    ]
                    rows.append(values)
                except ValueError:
                    continue
        print("\n----------------------------------------")
        print(f"Captured readings: {len(rows)}")
        if len(rows) < 80:
            print("\nRecording rejected.")
            print("Too few sensor readings were captured.")
            print("\nExpected:")
            print("Approximately 100 readings")
            print("\nReceived:")
            print(f"{len(rows)} readings")
            print("\nCheck:")
            print("- ESP32 sensor streaming sketch")
            print("- COM5")
            print("- Baud rate 115200")
            print("- Arduino Serial Monitor is closed")
            return
        timestamp = time.strftime(
            "%Y%m%d_%H%M%S"
        )
        filename = (
            f"{label}_{timestamp}.csv"
        )
        filepath = SAVE_DIR / filename
        with filepath.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.writer(file)
            writer.writerow([
                "accX",
                "accY",
                "accZ",
                "gyrX",
                "gyrY",
                "gyrZ"
            ])
            writer.writerows(rows)
        print("\n========================================")
        print("         RECORDING SUCCESSFUL")
        print("========================================")
        print(f"Label         : {label}")
        print(f"Readings      : {len(rows)}")
        print(f"File          : {filename}")
        print("\nSaved at:")
        print(filepath)
        print("\nCSV format:")
        print("accX, accY, accZ, gyrX, gyrY, gyrZ")
        print("========================================")
    except serial.SerialException as error:
        print("\n========================================")
        print("            SERIAL PORT ERROR")
        print("========================================")
        print(error)
        print("\nCheck:")
        print("- ESP32 is connected.")
        print("- Correct COM port is selected.")
        print("- Arduino Serial Monitor is closed.")
        print("- No other program is using COM5.")
    except OSError as error:
        print("\n========================================")
        print("             FILE SAVE ERROR")
        print("========================================")
        print(error)
        print("\nCheck that this folder exists:")
        print(SAVE_DIR)
if __name__ == "__main__":
    main()
