"""Initial schema - create all tables

Revision ID: 001
Revises: 
Create Date: 2025-01-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create gates table
    op.create_table(
        'gates',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('latitude', sa.Float(), nullable=True),
        sa.Column('longitude', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('code')
    )
    op.create_index(op.f('ix_gates_id'), 'gates', ['id'], unique=False)
    op.create_index(op.f('ix_gates_code'), 'gates', ['code'], unique=True)

    # Create distances table
    op.create_table(
        'distances',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('gate_from_id', sa.Integer(), nullable=False),
        sa.Column('gate_to_id', sa.Integer(), nullable=False),
        sa.Column('distance_km', sa.Float(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['gate_from_id'], ['gates.id'], ),
        sa.ForeignKeyConstraint(['gate_to_id'], ['gates.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('gate_from_id', 'gate_to_id', name='uq_gate_pair')
    )
    op.create_index(op.f('ix_distances_id'), 'distances', ['id'], unique=False)
    op.create_index('idx_gate_from', 'distances', ['gate_from_id'], unique=False)
    op.create_index('idx_gate_to', 'distances', ['gate_to_id'], unique=False)

    # Create toll_rates table
    op.create_table(
        'toll_rates',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('vehicle_type', sa.Enum('MOTORBIKE', 'CAR', 'TRUCK', 'BUS', 'UNKNOWN', name='vehicletype'), nullable=False),
        sa.Column('rate_per_km', sa.Float(), nullable=False),
        sa.Column('flat_rate', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_toll_rates_id'), 'toll_rates', ['id'], unique=False)

    # Create vehicles table
    op.create_table(
        'vehicles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('plate_text', sa.String(length=20), nullable=False),
        sa.Column('vehicle_type', sa.Enum('MOTORBIKE', 'CAR', 'TRUCK', 'BUS', 'UNKNOWN', name='vehicletype'), nullable=True),
        sa.Column('first_seen_at', sa.DateTime(), nullable=False),
        sa.Column('last_seen_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('plate_text')
    )
    op.create_index(op.f('ix_vehicles_id'), 'vehicles', ['id'], unique=False)
    op.create_index(op.f('ix_vehicles_plate_text'), 'vehicles', ['plate_text'], unique=True)

    # Create observations table
    op.create_table(
        'observations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('plate_text', sa.String(length=20), nullable=False),
        sa.Column('gate_id', sa.Integer(), nullable=False),
        sa.Column('vehicle_id', sa.Integer(), nullable=True),
        sa.Column('observed_at', sa.DateTime(), nullable=False),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('bbox_json', sa.Text(), nullable=True),
        sa.Column('image_path', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['gate_id'], ['gates.id'], ),
        sa.ForeignKeyConstraint(['vehicle_id'], ['vehicles.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_observations_id'), 'observations', ['id'], unique=False)
    op.create_index(op.f('ix_observations_plate_text'), 'observations', ['plate_text'], unique=False)
    op.create_index(op.f('ix_observations_observed_at'), 'observations', ['observed_at'], unique=False)
    op.create_index('idx_plate_gate_time', 'observations', ['plate_text', 'gate_id', 'observed_at'], unique=False)

    # Create trips table
    op.create_table(
        'trips',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('plate_text', sa.String(length=20), nullable=False),
        sa.Column('vehicle_id', sa.Integer(), nullable=True),
        sa.Column('entry_gate_id', sa.Integer(), nullable=False),
        sa.Column('entry_time', sa.DateTime(), nullable=False),
        sa.Column('exit_gate_id', sa.Integer(), nullable=True),
        sa.Column('exit_time', sa.DateTime(), nullable=True),
        sa.Column('distance_km', sa.Float(), nullable=True),
        sa.Column('fare_amount', sa.Float(), nullable=True),
        sa.Column('vehicle_type', sa.Enum('MOTORBIKE', 'CAR', 'TRUCK', 'BUS', 'UNKNOWN', name='vehicletype'), nullable=True),
        sa.Column('status', sa.Enum('OPEN', 'CLOSED', 'DISPUTED', name='tripstatus'), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['entry_gate_id'], ['gates.id'], ),
        sa.ForeignKeyConstraint(['exit_gate_id'], ['gates.id'], ),
        sa.ForeignKeyConstraint(['vehicle_id'], ['vehicles.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_trips_id'), 'trips', ['id'], unique=False)
    op.create_index(op.f('ix_trips_plate_text'), 'trips', ['plate_text'], unique=False)
    op.create_index(op.f('ix_trips_entry_time'), 'trips', ['entry_time'], unique=False)
    op.create_index(op.f('ix_trips_status'), 'trips', ['status'], unique=False)
    op.create_index('idx_plate_status', 'trips', ['plate_text', 'status'], unique=False)

    # Create audit_logs table
    op.create_table(
        'audit_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('event_type', sa.String(length=50), nullable=False),
        sa.Column('entity_type', sa.String(length=50), nullable=True),
        sa.Column('entity_id', sa.Integer(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_audit_logs_id'), 'audit_logs', ['id'], unique=False)
    op.create_index(op.f('ix_audit_logs_event_type'), 'audit_logs', ['event_type'], unique=False)
    op.create_index(op.f('ix_audit_logs_created_at'), 'audit_logs', ['created_at'], unique=False)


def downgrade() -> None:
    op.drop_table('audit_logs')
    op.drop_table('trips')
    op.drop_table('observations')
    op.drop_table('vehicles')
    op.drop_table('toll_rates')
    op.drop_table('distances')
    op.drop_table('gates')
