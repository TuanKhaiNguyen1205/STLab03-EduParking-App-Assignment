"""Unit tests for EduParking REQ-01 to REQ-05."""

from datetime import datetime, timedelta
import pytest

from parking_app import (
    is_valid_plate,
    parked_hours,
    parking_fee,
    occupancy_rate,
    ParkingLot
)

class TestReq01Plate:

    def test_positive_valid_plate(self):
        assert is_valid_plate("59A-12345") is True

    @pytest.mark.parametrize("plate", [
        "",
        "59a-12345",
        "59A12345",
        "59A-1234",
        "59A-123456",
        "A59-12345"
    ])
    def test_negative_invalid_plate(self, plate):
        assert is_valid_plate(plate) is False

    @pytest.mark.parametrize("plate", [
        "00A-00000",
        "99Z-99999"
    ])
    def test_edge_valid_plate(self, plate):
        assert is_valid_plate(plate) is True

class TestReq02ParkedHours:

    IN = datetime(2026, 12, 1, 8, 0)

    @pytest.mark.parametrize("minutes, expected", [
        (30, 1),
        (90, 2),
        (150, 3)
    ])
    def test_positive_parked_hours(self, minutes, expected):
        time_out = self.IN + timedelta(minutes=minutes)

        result = parked_hours(self.IN, time_out)

        assert result == expected

    def test_negative_invalid_time(self):
        time_out = self.IN - timedelta(minutes=1)

        with pytest.raises(ValueError, match="INVALID_TIME"):
            parked_hours(self.IN, time_out)

    @pytest.mark.parametrize("minutes, expected", [
        (1, 1),
        (59, 1),
        (60, 1),
        (61, 2),
        (120, 2),
        (121, 3)
    ])
    def test_edge_hour_boundaries(self, minutes, expected):
        time_out = self.IN + timedelta(minutes=minutes)

        assert parked_hours(self.IN, time_out) == expected

class TestReq03MotorbikeFee:

    @pytest.mark.parametrize("hours, expected", [
        (2, 5000),
        (3, 5000),
        (10, 17000)
    ])
    def test_positive_motorbike_fee(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected

    @pytest.mark.parametrize("hours", [0, -1])
    def test_negative_invalid_hours(self, hours):
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee("MOTORBIKE", hours)

    @pytest.mark.parametrize("hours, expected", [
        (1, 5000),
        (4, 5000),
        (5, 7000),
        (16, 29000),
        (17, 30000),
        (18, 30000)
    ])
    def test_edge_motorbike_fee_boundaries(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected

class TestReq04CarFee:

    IN = datetime(2026, 12, 1, 8, 0)

    @pytest.mark.parametrize("hours, expected", [
        (1, 20000),
        (5, 50000),
        (10, 100000)
    ])
    def test_positive_car_fee(self, hours, expected):
        assert parking_fee("CAR", hours) == expected

    def test_negative_invalid_vehicle(self):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            parking_fee("TRUCK", 1)

    def test_negative_invalid_vehicle_on_checkin(self):
        lot = ParkingLot(capacity=3)

        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            lot.check_in("59A-12345", "TRUCK", self.IN)

        assert lot.occupied == 0
        assert lot.inside == {}

    @pytest.mark.parametrize("hours, expected", [
        (1, 20000),
        (2, 20000),
        (3, 30000),
        (19, 190000),
        (20, 200000),
        (21, 200000)
    ])
    def test_edge_car_fee_boundaries(self, hours, expected):
        assert parking_fee("CAR", hours) == expected

class TestReq05OccupancyRate:

    def test_positive_occupancy_rate(self):
        assert occupancy_rate(5, 10) == pytest.approx(50.0)

    def test_positive_fractional_occupancy(self):
        assert occupancy_rate(1, 3) == pytest.approx(33.333333, abs=0.001)

    @pytest.mark.parametrize("capacity", [0, -1])
    def test_negative_invalid_capacity(self, capacity):
        with pytest.raises(ValueError, match="INVALID_CAPACITY"):
            occupancy_rate(1, capacity)

    def test_edge_empty_lot(self):
        assert occupancy_rate(0, 10) == 0

    def test_edge_full_lot(self):
        assert occupancy_rate(10, 10) == 100
