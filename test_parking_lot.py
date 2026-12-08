"""Unit test cho PHẦN B (REQ-06 đến REQ-12): lớp ParkingLot có state."""

from datetime import datetime, timedelta

import pytest

from parking_app import ParkingLot

TIME_IN = datetime(2026, 3, 1, 8, 0)
TIME_OUT = datetime(2026, 3, 1, 9, 30)


class ParkingLotCase:
    """Setup/Teardown dùng chung: mỗi test nhận một bãi giữ xe MỚI."""

    def setup_method(self):
        self.lot = ParkingLot(capacity=3)
        self.plate = "59A-12345"
        self.plate2 = "51B-67890"
        self.plate3 = "60C-11111"
        self.plate4 = "43D-22222"

    def teardown_method(self):
        self.lot.inside.clear()
        self.lot.debts.clear()
        self.lot.blacklist.clear()
        self.lot.occupied = 0
        self.lot.revenue = 0


# REQ-06: Điều kiện xe được vào bãi

class TestReq06CanEnter(ParkingLotCase):

    def test_positive_valid_vehicle_can_enter(self):
        assert self.lot.can_enter(self.plate)

    def test_negative_invalid_plate_cannot_enter(self):
        assert not self.lot.can_enter("59a-12345")

    def test_negative_blacklisted_vehicle_cannot_enter(self):
        self.lot.blacklist.add(self.plate)
        assert not self.lot.can_enter(self.plate)

    @pytest.mark.parametrize("debt, expected", [
        (99_999, True),
        (100_000, False),
        (100_001, False),
    ])
    def test_edge_debt_around_100000(self, debt, expected):
        self.lot.debts[self.plate] = debt
        assert self.lot.can_enter(self.plate) is expected

    @pytest.mark.parametrize("plate, blacklisted, debt", [
        ("INVALID", False, 0),
        ("59A-12345", True, 0),
        ("59A-12345", False, 100_000),
        ("59A-12345", False, 100_001),
    ])
    def test_negative_not_allowed_checkin(self, plate, blacklisted, debt):
        if blacklisted:
            self.lot.blacklist.add(plate)

        self.lot.debts[plate] = debt

        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(plate, "MOTORBIKE", TIME_IN)

        assert self.lot.occupied == 0
        assert self.lot.inside == {}


# REQ-07: Check-in thành công

class TestReq07CheckInSuccess(ParkingLotCase):

    def test_positive_occupied_increases_by_one(self):
        self.lot.check_in(self.plate, "MOTORBIKE", TIME_IN)
        assert self.lot.occupied == 1

    def test_positive_vehicle_is_recorded(self):
        self.lot.check_in(self.plate, "CAR", TIME_IN)
        assert self.lot.inside == {
            self.plate: ("CAR", TIME_IN)
        }

    def test_positive_two_vehicles_can_enter(self):
        self.lot.check_in(self.plate, "MOTORBIKE", TIME_IN)
        self.lot.check_in(self.plate2, "CAR", TIME_IN)

        assert self.lot.occupied == 2
        assert len(self.lot.inside) == 2

    def test_edge_last_available_slot_can_be_used(self):
        self.lot.check_in(self.plate, "MOTORBIKE", TIME_IN)
        self.lot.check_in(self.plate2, "CAR", TIME_IN)
        self.lot.check_in(self.plate3, "MOTORBIKE", TIME_IN)

        assert self.lot.occupied == self.lot.capacity
        assert len(self.lot.inside) == 3


# REQ-08: Bãi giữ xe đã đầy

class TestReq08LotFull(ParkingLotCase):

    def setup_method(self):
        super().setup_method()

        self.lot.check_in(self.plate, "MOTORBIKE", TIME_IN)
        self.lot.check_in(self.plate2, "CAR", TIME_IN)
        self.lot.check_in(self.plate3, "MOTORBIKE", TIME_IN)

    def test_negative_full_lot_raises(self):
        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(self.plate4, "CAR", TIME_IN)

    def test_negative_full_lot_keeps_state(self):
        occupied_before = self.lot.occupied
        inside_before = self.lot.inside.copy()
        revenue_before = self.lot.revenue
        debts_before = self.lot.debts.copy()
        blacklist_before = self.lot.blacklist.copy()

        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(self.plate4, "CAR", TIME_IN)

        assert self.lot.occupied == occupied_before
        assert self.lot.inside == inside_before
        assert self.lot.revenue == revenue_before
        assert self.lot.debts == debts_before
        assert self.lot.blacklist == blacklist_before

    def test_edge_vehicle_can_enter_after_checkout(self):
        self.lot.check_out(self.plate, TIME_OUT)

        self.lot.check_in(self.plate4, "CAR", TIME_OUT)

        assert self.lot.occupied == self.lot.capacity
        assert self.plate4 in self.lot.inside


# REQ-09: Không cho phép check-in trùng

class TestReq09DuplicateCheckIn(ParkingLotCase):

    def setup_method(self):
        super().setup_method()
        self.lot.check_in(self.plate, "MOTORBIKE", TIME_IN)

    def test_negative_duplicate_checkin_raises(self):
        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in(self.plate, "MOTORBIKE", TIME_IN)

    def test_negative_duplicate_checkin_keeps_occupied(self):
        occupied_before = self.lot.occupied
        inside_before = self.lot.inside.copy()

        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in(self.plate, "MOTORBIKE", TIME_IN)

        assert self.lot.occupied == occupied_before
        assert self.lot.inside == inside_before

    def test_positive_different_vehicle_can_enter(self):
        self.lot.check_in(self.plate2, "CAR", TIME_IN)

        assert self.lot.occupied == 2
        assert len(self.lot.inside) == 2

    def test_edge_duplicate_when_lot_is_full(self):
        self.lot.check_in(self.plate2, "CAR", TIME_IN)
        self.lot.check_in(self.plate3, "MOTORBIKE", TIME_IN)

        occupied_before = self.lot.occupied
        inside_before = self.lot.inside.copy()

        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(self.plate, "MOTORBIKE", TIME_IN)

        assert self.lot.occupied == occupied_before
        assert self.lot.inside == inside_before


# REQ-10: Check-out thành công và cộng dồn doanh thu

class TestReq10CheckOut(ParkingLotCase):

    def setup_method(self):
        super().setup_method()
        self.lot.check_in(self.plate, "MOTORBIKE", TIME_IN)

    def test_positive_checkout_returns_correct_fee(self):
        fee = self.lot.check_out(self.plate, TIME_OUT)

        assert fee == 5_000

    def test_positive_checkout_updates_state(self):
        fee = self.lot.check_out(self.plate, TIME_OUT)

        assert fee == 5_000
        assert self.lot.occupied == 0
        assert self.lot.inside == {}
        assert self.lot.revenue == 5_000

    def test_positive_fee_is_added_to_old_revenue(self):
        self.lot.revenue = 10_000

        fee = self.lot.check_out(self.plate, TIME_OUT)

        assert fee == 5_000
        assert self.lot.revenue == 15_000

    def test_positive_revenue_accumulates_after_two_checkouts(self):
        self.lot.check_in(self.plate2, "CAR", TIME_IN)

        fee1 = self.lot.check_out(self.plate, TIME_OUT)
        fee2 = self.lot.check_out(self.plate2, TIME_OUT)

        assert fee1 == 5_000
        assert fee2 == 20_000
        assert self.lot.revenue == 25_000
        assert self.lot.occupied == 0
        assert self.lot.inside == {}

    @pytest.mark.parametrize("minutes, expected_fee", [
        (239, 5_000),
        (240, 5_000),
        (241, 7_000),
    ])
    def test_edge_fee_around_four_hours(self, minutes, expected_fee):
        time_out = TIME_IN + timedelta(minutes=minutes)

        fee = self.lot.check_out(self.plate, time_out)

        assert fee == expected_fee
        assert self.lot.revenue == expected_fee
        assert self.lot.occupied == 0
        assert self.lot.inside == {}

    def test_negative_invalid_checkout_time_keeps_state(self):
        occupied_before = self.lot.occupied
        inside_before = self.lot.inside.copy()
        revenue_before = self.lot.revenue

        invalid_time = TIME_IN - timedelta(minutes=1)

        with pytest.raises(ValueError, match="INVALID_TIME"):
            self.lot.check_out(self.plate, invalid_time)

        assert self.lot.occupied == occupied_before
        assert self.lot.inside == inside_before
        assert self.lot.revenue == revenue_before


# REQ-11: Check-out xe không có trong bãi

class TestReq11NotInside(ParkingLotCase):

    def test_negative_vehicle_not_inside_raises(self):
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(self.plate, TIME_OUT)

    def test_negative_second_checkout_raises(self):
        self.lot.check_in(self.plate, "MOTORBIKE", TIME_IN)
        self.lot.check_out(self.plate, TIME_OUT)

        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(self.plate, TIME_OUT)

        assert self.lot.occupied == 0
        assert self.lot.inside == {}
        assert self.lot.revenue == 5_000

    def test_negative_not_inside_keeps_state(self):
        self.lot.check_in(self.plate2, "CAR", TIME_IN)

        occupied_before = self.lot.occupied
        inside_before = self.lot.inside.copy()
        revenue_before = self.lot.revenue

        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(self.plate, TIME_OUT)

        assert self.lot.occupied == occupied_before
        assert self.lot.inside == inside_before
        assert self.lot.revenue == revenue_before


# REQ-12: Phụ thu mất vé

class TestReq12LostTicket(ParkingLotCase):

    @pytest.mark.parametrize("vehicle, expected_fee", [
        ("MOTORBIKE", 55_000),
        ("CAR", 70_000),
    ])
    def test_positive_lost_ticket_adds_surcharge(self, vehicle, expected_fee):
        self.lot.check_in(self.plate, vehicle, TIME_IN)

        fee = self.lot.check_out(
            self.plate, TIME_OUT, lost_ticket=True
        )

        assert fee == expected_fee
        assert self.lot.occupied == 0
        assert self.lot.inside == {}

    @pytest.mark.parametrize("vehicle, expected_revenue", [
        ("MOTORBIKE", 55_000),
        ("CAR", 70_000),
    ])
    def test_positive_lost_ticket_updates_revenue(self, vehicle, expected_revenue):
        self.lot.check_in(self.plate, vehicle, TIME_IN)

        fee = self.lot.check_out(
            self.plate, TIME_OUT, lost_ticket=True
        )

        assert fee == expected_revenue
        assert self.lot.revenue == expected_revenue
        assert self.lot.occupied == 0
        assert self.lot.inside == {}

    def test_positive_lost_ticket_adds_to_old_revenue(self):
        self.lot.revenue = 10_000
        self.lot.check_in(self.plate, "MOTORBIKE", TIME_IN)

        fee = self.lot.check_out(
            self.plate, TIME_OUT, lost_ticket=True
        )

        assert fee == 55_000
        assert self.lot.revenue == 65_000
        assert self.lot.occupied == 0
        assert self.lot.inside == {}

    @pytest.mark.parametrize("vehicle, hours, expected_fee", [
        ("MOTORBIKE", 18, 80_000),
        ("CAR", 21, 250_000),
    ])
    def test_edge_lost_ticket_with_maximum_parking_fee(
        self, vehicle, hours, expected_fee
    ):
        self.lot.check_in(self.plate, vehicle, TIME_IN)

        time_out = TIME_IN + timedelta(hours=hours)

        fee = self.lot.check_out(
            self.plate, time_out, lost_ticket=True
        )

        assert fee == expected_fee
        assert self.lot.revenue == expected_fee
        assert self.lot.occupied == 0
        assert self.lot.inside == {}

    def test_negative_lost_ticket_vehicle_not_inside(self):
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(
                self.plate, TIME_OUT, lost_ticket=True
            )

        assert self.lot.occupied == 0
        assert self.lot.inside == {}
        assert self.lot.revenue == 0
