from datetime import datetime
from parking_app import ParkingLot

lot = ParkingLot(capacity=3)    # Dùng chung cho cả hai test -> sai


def test_check_in_increases_occupied():
    lot.check_in("59A-12345", "MOTORBIKE", datetime(2026, 3, 1, 8, 0))
    assert lot.occupied == 1


def test_new_parking_lot_is_empty():
    assert lot.occupied == 0
