# main.py
from datetime import datetime, timedelta

from src.data_collection import DataCollector


def main():
    collector = DataCollector()
    antes = int(input("Chest counter BEFORE the match: "))
    start = input("Start time (H:MM): ")
    end = input("End time (H:MM): ")
    despues = int(input("Chest counter AFTER the match: "))
    if despues < antes:
        raise ValueError("El contador final no puede ser menor al inicial")

    ahora = datetime.now()
    hoy = ahora.date()
    start_dt = datetime.combine(hoy, datetime.strptime(start, "%H:%M").time())
    end_dt = datetime.combine(hoy, datetime.strptime(end, "%H:%M").time())
    if end_dt <= start_dt:      # cruzó la medianoche
        start_dt -= timedelta(days=1)
    elif end_dt > ahora + timedelta(minutes=5):  # se jugó ayer
        start_dt -= timedelta(days=1)
        end_dt -= timedelta(days=1)

    texto = input("Drops, comma-separated (Enter if none): ")
    drops = [d.strip() for d in texto.split(",") if d.strip()]

    collector.register_match(
        build_mode="Zero_Build",
        game_mode="Squad",
        start=start_dt.strftime("%Y-%m-%d %H:%M"),
        end=end_dt.strftime("%Y-%m-%d %H:%M"),
        chests_opened=despues - antes,
        drops=drops,
    )


if __name__ == "__main__":
    main()