BEGIN;

CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL,
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> 2bb43dc99c8d

CREATE TABLE integration_outbox (
    id SERIAL NOT NULL,
    target VARCHAR(20) NOT NULL,
    source_service VARCHAR(30) NOT NULL,
    payload JSON NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    delivered_at TIMESTAMP WITH TIME ZONE,
    attempts INTEGER NOT NULL,
    last_error VARCHAR(200),
    PRIMARY KEY (id)
);

CREATE INDEX ix_integration_outbox_source_service ON integration_outbox (source_service);

CREATE INDEX outbox_pending ON integration_outbox (delivered_at, target);

CREATE TABLE users (
    id SERIAL NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    username VARCHAR(50) NOT NULL,
    email VARCHAR(254) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    department VARCHAR(100) NOT NULL,
    role VARCHAR(30) NOT NULL,
    account_status VARCHAR(20) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    last_login_at TIMESTAMP WITH TIME ZONE,
    PRIMARY KEY (id),
    CONSTRAINT user_status CHECK (account_status IN ('Active','Inactive','Suspended')),
    CONSTRAINT user_role CHECK (role IN ('Security Administrator','Security Analyst','Regular Employee/User','Auditor')),
    UNIQUE (email),
    UNIQUE (username)
);

CREATE TABLE asset_history (
    id SERIAL NOT NULL,
    asset_id INTEGER NOT NULL,
    actor_id INTEGER,
    action VARCHAR(20) NOT NULL,
    snapshot JSON NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    PRIMARY KEY (id),
    FOREIGN KEY(actor_id) REFERENCES users (id) ON DELETE SET NULL
);

CREATE INDEX ix_asset_history_asset_id ON asset_history (asset_id);

CREATE TABLE assets (
    id SERIAL NOT NULL,
    name VARCHAR(150) NOT NULL,
    asset_type VARCHAR(30) NOT NULL,
    ip_address VARCHAR(45) NOT NULL,
    operating_system VARCHAR(100),
    department VARCHAR(100) NOT NULL,
    owner_id INTEGER NOT NULL,
    location VARCHAR(200),
    criticality VARCHAR(15) NOT NULL,
    status VARCHAR(25) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT asset_type CHECK (asset_type IN ('Server','Workstation','Database','Application','Network Device','Cloud Resource')),
    CONSTRAINT asset_criticality CHECK (criticality IN ('Low','Medium','High','Critical')),
    CONSTRAINT asset_status CHECK (status IN ('Active','Inactive','Under Maintenance')),
    FOREIGN KEY(owner_id) REFERENCES users (id) ON DELETE RESTRICT
);

CREATE INDEX ix_assets_criticality ON assets (criticality);

CREATE INDEX ix_assets_department ON assets (department);

CREATE INDEX ix_assets_ip_address ON assets (ip_address);

CREATE INDEX ix_assets_name ON assets (name);

CREATE TABLE incidents (
    id SERIAL NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(100) NOT NULL,
    severity VARCHAR(15) NOT NULL,
    reporter_id INTEGER NOT NULL,
    asset_id INTEGER NOT NULL,
    assigned_analyst_id INTEGER,
    status VARCHAR(25) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    resolved_at TIMESTAMP WITH TIME ZONE,
    PRIMARY KEY (id),
    CONSTRAINT incident_severity CHECK (severity IN ('Low','Medium','High','Critical')),
    CONSTRAINT incident_status CHECK (status IN ('Open','Under Investigation','Mitigated','Resolved','Closed')),
    FOREIGN KEY(asset_id) REFERENCES assets (id) ON DELETE RESTRICT,
    FOREIGN KEY(assigned_analyst_id) REFERENCES users (id) ON DELETE RESTRICT,
    FOREIGN KEY(reporter_id) REFERENCES users (id) ON DELETE RESTRICT
);

CREATE INDEX ix_incidents_asset_id ON incidents (asset_id);

CREATE INDEX ix_incidents_assigned_analyst_id ON incidents (assigned_analyst_id);

CREATE INDEX ix_incidents_reporter_id ON incidents (reporter_id);

CREATE TABLE investigation_notes (
    id SERIAL NOT NULL,
    incident_id INTEGER NOT NULL,
    analyst_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    PRIMARY KEY (id),
    FOREIGN KEY(analyst_id) REFERENCES users (id) ON DELETE RESTRICT,
    FOREIGN KEY(incident_id) REFERENCES incidents (id) ON DELETE RESTRICT
);

CREATE INDEX ix_investigation_notes_incident_id ON investigation_notes (incident_id);

INSERT INTO alembic_version (version_num) VALUES ('2bb43dc99c8d') RETURNING alembic_version.version_num;

COMMIT;
