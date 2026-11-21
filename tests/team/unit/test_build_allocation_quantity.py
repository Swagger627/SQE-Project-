"""BR1 (limit): a build allocation must not exceed the stock item's unallocated quantity.

Unit under test (unmodified upstream code):
    upstream/InvenTree/src/backend/InvenTree/build/serializers.py
    BuildAllocationItemSerializer.validate(); the 'Available quantity (...) exceeded' check.

Phase 04B toolchain check: one valid and one invalid case at the boundary.
All data is synthetic and lives in pytest-django's isolated test database.
"""

from decimal import Decimal

import pytest

from build.models import Build, BuildLine
from build.serializers import BuildAllocationItemSerializer
from build.validators import generate_next_build_reference
from part.models import BomItem, Part
from stock.models import StockItem

STOCK_QUANTITY = Decimal('10')


@pytest.fixture
def allocation_setup(db):
    """An assembly with one untracked component, an active build order and one stock item of 10."""
    assembly = Part.objects.create(name='SQE Assembly', description='synthetic', assembly=True)
    component = Part.objects.create(name='SQE Component', description='synthetic', component=True)
    BomItem.objects.create(part=assembly, sub_part=component, quantity=2)

    build = Build.objects.create(
        reference=generate_next_build_reference(), title='SQE test build', part=assembly, quantity=5
    )
    if not BuildLine.objects.filter(build=build).exists():
        build.create_build_line_items()
    line = BuildLine.objects.get(build=build, bom_item__sub_part=component)

    stock = StockItem.objects.create(part=component, quantity=STOCK_QUANTITY)
    return build, line, stock


def run_validation(build, line, stock, quantity):
    serializer = BuildAllocationItemSerializer(
        data={'build_line': line.pk, 'stock_item': stock.pk, 'quantity': str(quantity)},
        context={'build': build},
    )
    return serializer.is_valid(), serializer


def test_quantity_equal_to_available_is_accepted(allocation_setup):
    build, line, stock = allocation_setup
    assert stock.unallocated_quantity() == STOCK_QUANTITY

    valid, serializer = run_validation(build, line, stock, STOCK_QUANTITY)

    assert valid, serializer.errors
    assert serializer.validated_data['quantity'] == STOCK_QUANTITY


def test_quantity_above_available_is_rejected(allocation_setup):
    build, line, stock = allocation_setup

    valid, serializer = run_validation(build, line, stock, STOCK_QUANTITY + 1)

    assert not valid
    assert 'quantity' in serializer.errors
    assert 'Available quantity (10) exceeded' in str(serializer.errors['quantity'])
