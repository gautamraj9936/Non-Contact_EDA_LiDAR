import os, time, datetime
import pandas as pd
from brainflow.board_shim import BoardShim, BoardIds, BrainFlowInputParams, BrainFlowPresets


class EmotiBitRecorder:
    def __init__(self, save_dir, ip_address=None, timeout=20,
                 serial_port=None, session_name=None):
        self.save_dir = os.path.abspath(save_dir)
        os.makedirs(self.save_dir, exist_ok=True)
        self.board_id = BoardIds.EMOTIBIT_BOARD.value
        self.params = BrainFlowInputParams()
        if ip_address:
            self.params.ip_address = ip_address
            self.params.timeout = timeout
        if serial_port:
            self.params.serial_port = serial_port
        self.board = BoardShim(self.board_id, self.params)
        self.recording_name = session_name or f"sub01_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.started = False
        self.default_headers = ["Unknown_1","Accel_X","Accel_Y","Accel_Z","Gyro_X","Gyro_Y","Gyro_Z",
                                "Mag_X","Mag_Y","Mag_Z","Timestamp","Unknown_2"]
        self.aux_headers = ["Unknown_1","PPG_IR","PPG_Red","PPG_Green","Timestamp","Unknown_2"]
        self.anc_headers = ["Unknown_1","EDA","Temp_1","Temp_2","Timestamp","Unknown_2"]

    def start(self):
        BoardShim.enable_dev_board_logger()
        self.board.prepare_session()
        self.board.start_stream()
        self.started = True
        print(f"[INFO] [EmotiBit] Recording started -> {self.recording_name}")

    def stop(self):
        if not self.started:
            print("[EmotiBit] Not started, skipping stop.")
            return []
        try:
            self.board.stop_stream()
        except Exception as e:
            print("[EmotiBit] warning: stop_stream:", e)
        time.sleep(0.1)
        dd = self.board.get_board_data(preset=BrainFlowPresets.DEFAULT_PRESET)
        da = self.board.get_board_data(preset=BrainFlowPresets.AUXILIARY_PRESET)
        dn = self.board.get_board_data(preset=BrainFlowPresets.ANCILLARY_PRESET)
        self.board.release_session()
        self.started = False
        saved = []
        for data, headers, suffix in [
            (dd, self.default_headers, "acc_gyro"),
            (da, self.aux_headers,     "ppg"),
            (dn, self.anc_headers,     "eda_temp"),
        ]:
            if data.size > 0:
                n = data.shape[0]
                cols = list(headers[:n]) + [f"ch{i}" for i in range(len(headers[:n]), n)]
                df = pd.DataFrame(data.T, columns=cols)
                path = os.path.join(self.save_dir, f"{self.recording_name}_{suffix}.csv")
                df.to_csv(path, index=False)
                saved.append(path)
        print("[EmotiBit] Recording stopped, files saved:", saved)
        return saved