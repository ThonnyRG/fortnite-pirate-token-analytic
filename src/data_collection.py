# src/data_collector.py
import pandas as pd
from pathlib import Path
from datetime import datetime

BUILD_MODES = {"Build", "Zero_Build"}
GAME_MODES = {"Solo", "Duo", "Trios", "Squad"}
DROP_TYPES = {
    "Gizmo", "Loading_Screen", "Jam_Track", "Pickaxe",
    "Backbling", "Vehicle_Decal", "Pirate_Shop_Access", "Gold_Outfit",
}


class DataCollector:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.matches_file = self.data_dir / "matches.csv"
        self.drops_file = self.data_dir / "drops.csv"

    def _next_match_id(self) -> int:
        if not self.matches_file.exists():
            return 1
        ids = pd.read_csv(self.matches_file, usecols=["match_id"])["match_id"]
        return int(ids.max()) + 1

    @staticmethod
    def _append(df: pd.DataFrame, path: Path) -> None:
        df.to_csv(path, mode="a", header=not path.exists(), index=False)
   
    # Golden hours Saturday 2:00pm to 4:00 pm and 9:00pm to 11:00pm boost 1.5x
    def _calculate_multiplier(self, start_time: datetime) -> float:
        if start_time.weekday() == 5:  # Saturday
            if (14 <= start_time.hour < 16) or (21 <= start_time.hour < 23):
                return 1.5
        return 1.0
    


    def register_match(self, build_mode, game_mode, start, end,
                       chests_opened, drops=None) -> int:
        drops = drops or []

        if build_mode not in BUILD_MODES:
            raise ValueError(f"build_mode inválido: {build_mode}")
        if game_mode not in GAME_MODES:
            raise ValueError(f"game_mode inválido: {game_mode}")
        invalid = set(drops) - DROP_TYPES
        if invalid:
            raise ValueError(f"drops inválidos: {invalid}")

        start_dt = datetime.strptime(start, "%Y-%m-%d %H:%M")
        end_dt = datetime.strptime(end, "%Y-%m-%d %H:%M")
        duration_min = (end_dt - start_dt).total_seconds() / 60
        
        
        if duration_min <= 0:
            raise ValueError("end debe ser posterior a start")

        match_id = self._next_match_id()



        match_row = {
            "match_id": match_id,
            "start_time": start_dt,
            "end_time": end_dt,
            "build_mode": build_mode,
            "game_mode": game_mode,
            "duration_min": round(duration_min, 1),
            "chests_opened": chests_opened,
            "multiplier": self._calculate_multiplier(start_dt),
        }
        self._append(pd.DataFrame([match_row]), self.matches_file)

        if drops:
            self._append(
                pd.DataFrame({"match_id": match_id, "drop_type": drops}),
                self.drops_file,
            )

        print(f"Partida {match_id} registrada | {len(drops)} drop(s)")
        return match_id