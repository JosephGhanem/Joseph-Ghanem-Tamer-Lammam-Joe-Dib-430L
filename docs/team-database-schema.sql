-- Reference DDL exported from the combined SQLAlchemy metadata.

-- Use Alembic migrations to initialize/upgrade the database; this file documents tables.

-- Migration-only triggers are defined in migrations/versions, not in this metadata export.


CREATE TABLE audit_receipts (
	key VARCHAR(200) NOT NULL,
	payload_hash VARCHAR(64) NOT NULL,
	log_id INTEGER NOT NULL,
	PRIMARY KEY (key)
)

;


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
)

;

CREATE INDEX outbox_pending ON integration_outbox (delivered_at, target);

CREATE INDEX ix_integration_outbox_source_service ON integration_outbox (source_service);


CREATE TABLE notification_receipts (
	key VARCHAR(200) NOT NULL,
	payload_hash VARCHAR(64) NOT NULL,
	notification_id INTEGER NOT NULL,
	PRIMARY KEY (key)
)

;


CREATE TABLE threats (
	id SERIAL NOT NULL,
	threat_type VARCHAR(30) NOT NULL,
	threat_value VARCHAR(512) NOT NULL,
	description TEXT NOT NULL,
	severity VARCHAR(15) NOT NULL,
	source VARCHAR(255) NOT NULL,
	date_added TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT uq_threat_indicator UNIQUE (threat_type, threat_value),
	CONSTRAINT threat_type CHECK (threat_type IN ('IP Address','Domain','File Hash','Malware Signature','Other indicators')),
	CONSTRAINT threat_severity CHECK (severity IN ('Low','Medium','High','Critical'))
)

;

CREATE INDEX ix_threats_date_added ON threats (date_added);

CREATE INDEX ix_threats_severity ON threats (severity);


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
	CONSTRAINT user_role CHECK (role IN ('Security Administrator','Security Analyst','Regular Employee/User','Auditor')),
	CONSTRAINT user_status CHECK (account_status IN ('Active','Inactive','Suspended')),
	UNIQUE (username),
	UNIQUE (email)
)

;


CREATE TABLE action_history (
	id SERIAL NOT NULL,
	action_id INTEGER NOT NULL,
	playbook_id INTEGER NOT NULL,
	actor_id INTEGER,
	previous_status VARCHAR(15),
	status VARCHAR(15) NOT NULL,
	assigned_user_id INTEGER,
	description TEXT NOT NULL,
	step_number INTEGER NOT NULL,
	changed_at TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(actor_id) REFERENCES users (id) ON DELETE RESTRICT
)

;

CREATE INDEX ix_action_history_playbook_id ON action_history (playbook_id);

CREATE INDEX ix_action_history_action_id ON action_history (action_id);


CREATE TABLE asset_history (
	id SERIAL NOT NULL,
	asset_id INTEGER NOT NULL,
	actor_id INTEGER,
	action VARCHAR(20) NOT NULL,
	snapshot JSON NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(actor_id) REFERENCES users (id) ON DELETE SET NULL
)

;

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
	CONSTRAINT asset_criticality CHECK (criticality IN ('Low','Medium','High','Critical')),
	CONSTRAINT asset_status CHECK (status IN ('Active','Inactive','Under Maintenance')),
	CONSTRAINT asset_type CHECK (asset_type IN ('Server','Workstation','Database','Application','Network Device','Cloud Resource')),
	FOREIGN KEY(owner_id) REFERENCES users (id) ON DELETE RESTRICT
)

;

CREATE INDEX ix_assets_department ON assets (department);

CREATE INDEX ix_assets_ip_address ON assets (ip_address);

CREATE INDEX ix_assets_name ON assets (name);

CREATE INDEX ix_assets_criticality ON assets (criticality);


CREATE TABLE logs (
	id SERIAL NOT NULL,
	user_id INTEGER,
	original_user_id INTEGER,
	action VARCHAR(100) NOT NULL,
	description TEXT NOT NULL,
	timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
	severity VARCHAR(15) NOT NULL,
	related_service VARCHAR(60) NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT log_severity CHECK (severity IN ('Information','Warning','Error','Critical')),
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE RESTRICT
)

;

CREATE INDEX ix_logs_original_user_id ON logs (original_user_id);

CREATE INDEX ix_logs_severity ON logs (severity);

CREATE INDEX ix_logs_action ON logs (action);

CREATE INDEX ix_logs_related_service ON logs (related_service);

CREATE INDEX ix_logs_user_id ON logs (user_id);

CREATE INDEX ix_logs_timestamp ON logs (timestamp);


CREATE TABLE notifications (
	id SERIAL NOT NULL,
	user_id INTEGER NOT NULL,
	title VARCHAR(200) NOT NULL,
	message TEXT NOT NULL,
	notification_type VARCHAR(30) NOT NULL,
	severity VARCHAR(15) NOT NULL,
	status VARCHAR(10) NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
	read_at TIMESTAMP WITH TIME ZONE,
	PRIMARY KEY (id),
	CONSTRAINT notification_type CHECK (notification_type IN ('Incident Assignment','Security Alert','System Notification','Threat Alert','Vulnerability Alert')),
	CONSTRAINT notification_severity CHECK (severity IN ('Low','Medium','High','Critical')),
	CONSTRAINT notification_status CHECK (status IN ('Unread','Read')),
	CONSTRAINT notification_read_date CHECK ((status = 'Read') = (read_at IS NOT NULL)),
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE RESTRICT
)

;

CREATE INDEX ix_notifications_status ON notifications (status);

CREATE INDEX ix_notifications_user_id ON notifications (user_id);

CREATE INDEX ix_notifications_severity ON notifications (severity);

CREATE INDEX ix_notifications_notification_type ON notifications (notification_type);


CREATE TABLE playbooks (
	id SERIAL NOT NULL,
	name VARCHAR(200) NOT NULL,
	description TEXT NOT NULL,
	incident_category VARCHAR(100) NOT NULL,
	severity VARCHAR(15) NOT NULL,
	created_by INTEGER NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT playbook_severity CHECK (severity IN ('Low','Medium','High','Critical')),
	FOREIGN KEY(created_by) REFERENCES users (id) ON DELETE RESTRICT
)

;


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
	FOREIGN KEY(reporter_id) REFERENCES users (id) ON DELETE RESTRICT,
	FOREIGN KEY(asset_id) REFERENCES assets (id) ON DELETE RESTRICT,
	FOREIGN KEY(assigned_analyst_id) REFERENCES users (id) ON DELETE RESTRICT
)

;

CREATE INDEX ix_incidents_reporter_id ON incidents (reporter_id);

CREATE INDEX ix_incidents_asset_id ON incidents (asset_id);

CREATE INDEX ix_incidents_assigned_analyst_id ON incidents (assigned_analyst_id);


CREATE TABLE response_actions (
	id SERIAL NOT NULL,
	playbook_id INTEGER NOT NULL,
	description TEXT NOT NULL,
	step_number INTEGER NOT NULL,
	status VARCHAR(15) NOT NULL,
	assigned_user_id INTEGER,
	completed_at TIMESTAMP WITH TIME ZONE,
	PRIMARY KEY (id),
	CONSTRAINT uq_playbook_step UNIQUE (playbook_id, step_number),
	CONSTRAINT action_step CHECK (step_number > 0),
	CONSTRAINT action_status CHECK (status IN ('Pending','In Progress','Completed')),
	CONSTRAINT action_completion CHECK ((status = 'Completed') = (completed_at IS NOT NULL)),
	FOREIGN KEY(playbook_id) REFERENCES playbooks (id) ON DELETE CASCADE,
	FOREIGN KEY(assigned_user_id) REFERENCES users (id) ON DELETE RESTRICT
)

;

CREATE INDEX ix_response_actions_playbook_id ON response_actions (playbook_id);


CREATE TABLE vulnerabilities (
	id SERIAL NOT NULL,
	title VARCHAR(200) NOT NULL,
	description TEXT NOT NULL,
	cve_identifier VARCHAR(40) NOT NULL,
	cvss_score NUMERIC(3, 1) NOT NULL,
	severity VARCHAR(15) NOT NULL,
	asset_id INTEGER NOT NULL,
	discovery_source VARCHAR(255) NOT NULL,
	status VARCHAR(25) NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
	resolved_at TIMESTAMP WITH TIME ZONE,
	PRIMARY KEY (id),
	CONSTRAINT vulnerability_cvss CHECK (cvss_score >= 0 AND cvss_score <= 10),
	CONSTRAINT vulnerability_severity CHECK (severity IN ('Low','Medium','High','Critical')),
	CONSTRAINT vulnerability_status CHECK (status IN ('Open','Under Investigation','In Progress','Resolved','Closed')),
	CONSTRAINT vulnerability_resolution CHECK ((status IN ('Resolved','Closed')) = (resolved_at IS NOT NULL)),
	FOREIGN KEY(asset_id) REFERENCES assets (id) ON DELETE RESTRICT
)

;

CREATE INDEX ix_vulnerabilities_asset_id ON vulnerabilities (asset_id);

CREATE INDEX ix_vulnerabilities_status ON vulnerabilities (status);

CREATE INDEX ix_vulnerabilities_severity ON vulnerabilities (severity);

CREATE INDEX ix_vulnerabilities_cve_identifier ON vulnerabilities (cve_identifier);


CREATE TABLE investigation_notes (
	id SERIAL NOT NULL,
	incident_id INTEGER NOT NULL,
	analyst_id INTEGER NOT NULL,
	content TEXT NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(incident_id) REFERENCES incidents (id) ON DELETE RESTRICT,
	FOREIGN KEY(analyst_id) REFERENCES users (id) ON DELETE RESTRICT
)

;

CREATE INDEX ix_investigation_notes_incident_id ON investigation_notes (incident_id);
