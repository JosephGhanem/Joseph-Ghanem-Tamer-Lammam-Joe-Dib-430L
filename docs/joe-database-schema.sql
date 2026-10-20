--
-- PostgreSQL database dump
--

\restrict 3SmgIvYPIpszfXYiyAdKqlrxfScdrYMYA46CAvniiBHu6mNjyeCzg3vGGc9a8Gf

-- Dumped from database version 17.11 (Debian 17.11-1.pgdg13+2)
-- Dumped by pg_dump version 17.11 (Debian 17.11-1.pgdg13+2)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: tamer_reject_log_update(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.tamer_reject_log_update() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
        BEGIN RAISE EXCEPTION 'Audit records cannot be updated' USING ERRCODE = '23514'; END;
    $$;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: action_history; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.action_history (
    id integer NOT NULL,
    action_id integer NOT NULL,
    playbook_id integer NOT NULL,
    actor_id integer,
    previous_status character varying(15),
    status character varying(15) NOT NULL,
    assigned_user_id integer,
    description text NOT NULL,
    step_number integer NOT NULL,
    changed_at timestamp with time zone NOT NULL
);


--
-- Name: action_history_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.action_history_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: action_history_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.action_history_id_seq OWNED BY public.action_history.id;


--
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


--
-- Name: asset_history; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.asset_history (
    id integer NOT NULL,
    asset_id integer NOT NULL,
    actor_id integer,
    action character varying(20) NOT NULL,
    snapshot json NOT NULL,
    created_at timestamp with time zone NOT NULL
);


--
-- Name: asset_history_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.asset_history_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: asset_history_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.asset_history_id_seq OWNED BY public.asset_history.id;


--
-- Name: assets; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.assets (
    id integer NOT NULL,
    name character varying(150) NOT NULL,
    asset_type character varying(30) NOT NULL,
    ip_address character varying(45) NOT NULL,
    operating_system character varying(100),
    department character varying(100) NOT NULL,
    owner_id integer NOT NULL,
    location character varying(200),
    criticality character varying(15) NOT NULL,
    status character varying(25) NOT NULL,
    CONSTRAINT asset_criticality CHECK (((criticality)::text = ANY ((ARRAY['Low'::character varying, 'Medium'::character varying, 'High'::character varying, 'Critical'::character varying])::text[]))),
    CONSTRAINT asset_status CHECK (((status)::text = ANY ((ARRAY['Active'::character varying, 'Inactive'::character varying, 'Under Maintenance'::character varying])::text[]))),
    CONSTRAINT asset_type CHECK (((asset_type)::text = ANY ((ARRAY['Server'::character varying, 'Workstation'::character varying, 'Database'::character varying, 'Application'::character varying, 'Network Device'::character varying, 'Cloud Resource'::character varying])::text[])))
);


--
-- Name: assets_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.assets_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: assets_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.assets_id_seq OWNED BY public.assets.id;


--
-- Name: audit_receipts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.audit_receipts (
    key character varying(200) NOT NULL,
    payload_hash character varying(64) NOT NULL,
    log_id integer NOT NULL
);


--
-- Name: incidents; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.incidents (
    id integer NOT NULL,
    title character varying(200) NOT NULL,
    description text NOT NULL,
    category character varying(100) NOT NULL,
    severity character varying(15) NOT NULL,
    reporter_id integer NOT NULL,
    asset_id integer NOT NULL,
    assigned_analyst_id integer,
    status character varying(25) NOT NULL,
    created_at timestamp with time zone NOT NULL,
    resolved_at timestamp with time zone,
    CONSTRAINT incident_severity CHECK (((severity)::text = ANY ((ARRAY['Low'::character varying, 'Medium'::character varying, 'High'::character varying, 'Critical'::character varying])::text[]))),
    CONSTRAINT incident_status CHECK (((status)::text = ANY ((ARRAY['Open'::character varying, 'Under Investigation'::character varying, 'Mitigated'::character varying, 'Resolved'::character varying, 'Closed'::character varying])::text[])))
);


--
-- Name: incidents_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.incidents_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: incidents_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.incidents_id_seq OWNED BY public.incidents.id;


--
-- Name: integration_outbox; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.integration_outbox (
    id integer NOT NULL,
    target character varying(20) NOT NULL,
    source_service character varying(30) NOT NULL,
    payload json NOT NULL,
    created_at timestamp with time zone NOT NULL,
    delivered_at timestamp with time zone,
    attempts integer NOT NULL,
    last_error character varying(200)
);


--
-- Name: integration_outbox_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.integration_outbox_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: integration_outbox_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.integration_outbox_id_seq OWNED BY public.integration_outbox.id;


--
-- Name: investigation_notes; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.investigation_notes (
    id integer NOT NULL,
    incident_id integer NOT NULL,
    analyst_id integer NOT NULL,
    content text NOT NULL,
    created_at timestamp with time zone NOT NULL
);


--
-- Name: investigation_notes_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.investigation_notes_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: investigation_notes_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.investigation_notes_id_seq OWNED BY public.investigation_notes.id;


--
-- Name: logs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.logs (
    id integer NOT NULL,
    user_id integer,
    action character varying(100) NOT NULL,
    description text NOT NULL,
    "timestamp" timestamp with time zone NOT NULL,
    severity character varying(15) NOT NULL,
    related_service character varying(60) NOT NULL,
    original_user_id integer,
    CONSTRAINT log_severity CHECK (((severity)::text = ANY ((ARRAY['Information'::character varying, 'Warning'::character varying, 'Error'::character varying, 'Critical'::character varying])::text[])))
);


--
-- Name: logs_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.logs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: logs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.logs_id_seq OWNED BY public.logs.id;


--
-- Name: notification_receipts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notification_receipts (
    key character varying(200) NOT NULL,
    payload_hash character varying(64) NOT NULL,
    notification_id integer NOT NULL
);


--
-- Name: notifications; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notifications (
    id integer NOT NULL,
    user_id integer NOT NULL,
    title character varying(200) NOT NULL,
    message text NOT NULL,
    notification_type character varying(30) NOT NULL,
    severity character varying(15) NOT NULL,
    status character varying(10) NOT NULL,
    created_at timestamp with time zone NOT NULL,
    read_at timestamp with time zone,
    CONSTRAINT notification_read_date CHECK ((((status)::text = 'Read'::text) = (read_at IS NOT NULL))),
    CONSTRAINT notification_severity CHECK (((severity)::text = ANY ((ARRAY['Low'::character varying, 'Medium'::character varying, 'High'::character varying, 'Critical'::character varying])::text[]))),
    CONSTRAINT notification_status CHECK (((status)::text = ANY ((ARRAY['Unread'::character varying, 'Read'::character varying])::text[]))),
    CONSTRAINT notification_type CHECK (((notification_type)::text = ANY ((ARRAY['Incident Assignment'::character varying, 'Security Alert'::character varying, 'System Notification'::character varying, 'Threat Alert'::character varying, 'Vulnerability Alert'::character varying])::text[])))
);


--
-- Name: notifications_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.notifications_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: notifications_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.notifications_id_seq OWNED BY public.notifications.id;


--
-- Name: playbooks; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.playbooks (
    id integer NOT NULL,
    name character varying(200) NOT NULL,
    description text NOT NULL,
    incident_category character varying(100) NOT NULL,
    severity character varying(15) NOT NULL,
    created_by integer NOT NULL,
    created_at timestamp with time zone NOT NULL,
    CONSTRAINT playbook_severity CHECK (((severity)::text = ANY ((ARRAY['Low'::character varying, 'Medium'::character varying, 'High'::character varying, 'Critical'::character varying])::text[])))
);


--
-- Name: playbooks_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.playbooks_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: playbooks_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.playbooks_id_seq OWNED BY public.playbooks.id;


--
-- Name: response_actions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.response_actions (
    id integer NOT NULL,
    playbook_id integer NOT NULL,
    description text NOT NULL,
    step_number integer NOT NULL,
    status character varying(15) NOT NULL,
    assigned_user_id integer,
    completed_at timestamp with time zone,
    CONSTRAINT action_completion CHECK ((((status)::text = 'Completed'::text) = (completed_at IS NOT NULL))),
    CONSTRAINT action_status CHECK (((status)::text = ANY ((ARRAY['Pending'::character varying, 'In Progress'::character varying, 'Completed'::character varying])::text[]))),
    CONSTRAINT action_step CHECK ((step_number > 0))
);


--
-- Name: response_actions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.response_actions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: response_actions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.response_actions_id_seq OWNED BY public.response_actions.id;


--
-- Name: threats; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.threats (
    id integer NOT NULL,
    threat_type character varying(30) NOT NULL,
    threat_value character varying(512) NOT NULL,
    description text NOT NULL,
    severity character varying(15) NOT NULL,
    source character varying(255) NOT NULL,
    date_added timestamp with time zone NOT NULL,
    CONSTRAINT threat_severity CHECK (((severity)::text = ANY ((ARRAY['Low'::character varying, 'Medium'::character varying, 'High'::character varying, 'Critical'::character varying])::text[]))),
    CONSTRAINT threat_type CHECK (((threat_type)::text = ANY ((ARRAY['IP Address'::character varying, 'Domain'::character varying, 'File Hash'::character varying, 'Malware Signature'::character varying, 'Other indicators'::character varying])::text[])))
);


--
-- Name: threats_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.threats_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: threats_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.threats_id_seq OWNED BY public.threats.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.users (
    id integer NOT NULL,
    full_name character varying(150) NOT NULL,
    username character varying(50) NOT NULL,
    email character varying(254) NOT NULL,
    password_hash character varying(255) NOT NULL,
    department character varying(100) NOT NULL,
    role character varying(30) NOT NULL,
    account_status character varying(20) NOT NULL,
    created_at timestamp with time zone NOT NULL,
    last_login_at timestamp with time zone,
    CONSTRAINT user_role CHECK (((role)::text = ANY ((ARRAY['Security Administrator'::character varying, 'Security Analyst'::character varying, 'Regular Employee/User'::character varying, 'Auditor'::character varying])::text[]))),
    CONSTRAINT user_status CHECK (((account_status)::text = ANY ((ARRAY['Active'::character varying, 'Inactive'::character varying, 'Suspended'::character varying])::text[])))
);


--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: vulnerabilities; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.vulnerabilities (
    id integer NOT NULL,
    title character varying(200) NOT NULL,
    description text NOT NULL,
    cve_identifier character varying(40) NOT NULL,
    cvss_score numeric(3,1) NOT NULL,
    severity character varying(15) NOT NULL,
    asset_id integer NOT NULL,
    discovery_source character varying(255) NOT NULL,
    status character varying(25) NOT NULL,
    created_at timestamp with time zone NOT NULL,
    resolved_at timestamp with time zone,
    CONSTRAINT vulnerability_cvss CHECK (((cvss_score >= (0)::numeric) AND (cvss_score <= (10)::numeric))),
    CONSTRAINT vulnerability_resolution CHECK ((((status)::text = ANY ((ARRAY['Resolved'::character varying, 'Closed'::character varying])::text[])) = (resolved_at IS NOT NULL))),
    CONSTRAINT vulnerability_severity CHECK (((severity)::text = ANY ((ARRAY['Low'::character varying, 'Medium'::character varying, 'High'::character varying, 'Critical'::character varying])::text[]))),
    CONSTRAINT vulnerability_status CHECK (((status)::text = ANY ((ARRAY['Open'::character varying, 'Under Investigation'::character varying, 'In Progress'::character varying, 'Resolved'::character varying, 'Closed'::character varying])::text[])))
);


--
-- Name: vulnerabilities_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.vulnerabilities_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: vulnerabilities_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.vulnerabilities_id_seq OWNED BY public.vulnerabilities.id;


--
-- Name: action_history id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.action_history ALTER COLUMN id SET DEFAULT nextval('public.action_history_id_seq'::regclass);


--
-- Name: asset_history id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.asset_history ALTER COLUMN id SET DEFAULT nextval('public.asset_history_id_seq'::regclass);


--
-- Name: assets id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.assets ALTER COLUMN id SET DEFAULT nextval('public.assets_id_seq'::regclass);


--
-- Name: incidents id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.incidents ALTER COLUMN id SET DEFAULT nextval('public.incidents_id_seq'::regclass);


--
-- Name: integration_outbox id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.integration_outbox ALTER COLUMN id SET DEFAULT nextval('public.integration_outbox_id_seq'::regclass);


--
-- Name: investigation_notes id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.investigation_notes ALTER COLUMN id SET DEFAULT nextval('public.investigation_notes_id_seq'::regclass);


--
-- Name: logs id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.logs ALTER COLUMN id SET DEFAULT nextval('public.logs_id_seq'::regclass);


--
-- Name: notifications id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications ALTER COLUMN id SET DEFAULT nextval('public.notifications_id_seq'::regclass);


--
-- Name: playbooks id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.playbooks ALTER COLUMN id SET DEFAULT nextval('public.playbooks_id_seq'::regclass);


--
-- Name: response_actions id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.response_actions ALTER COLUMN id SET DEFAULT nextval('public.response_actions_id_seq'::regclass);


--
-- Name: threats id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.threats ALTER COLUMN id SET DEFAULT nextval('public.threats_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Name: vulnerabilities id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vulnerabilities ALTER COLUMN id SET DEFAULT nextval('public.vulnerabilities_id_seq'::regclass);


--
-- Name: action_history action_history_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.action_history
    ADD CONSTRAINT action_history_pkey PRIMARY KEY (id);


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: asset_history asset_history_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.asset_history
    ADD CONSTRAINT asset_history_pkey PRIMARY KEY (id);


--
-- Name: assets assets_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.assets
    ADD CONSTRAINT assets_pkey PRIMARY KEY (id);


--
-- Name: audit_receipts audit_receipts_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_receipts
    ADD CONSTRAINT audit_receipts_pkey PRIMARY KEY (key);


--
-- Name: incidents incidents_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.incidents
    ADD CONSTRAINT incidents_pkey PRIMARY KEY (id);


--
-- Name: integration_outbox integration_outbox_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.integration_outbox
    ADD CONSTRAINT integration_outbox_pkey PRIMARY KEY (id);


--
-- Name: investigation_notes investigation_notes_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.investigation_notes
    ADD CONSTRAINT investigation_notes_pkey PRIMARY KEY (id);


--
-- Name: logs logs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.logs
    ADD CONSTRAINT logs_pkey PRIMARY KEY (id);


--
-- Name: notification_receipts notification_receipts_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notification_receipts
    ADD CONSTRAINT notification_receipts_pkey PRIMARY KEY (key);


--
-- Name: notifications notifications_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_pkey PRIMARY KEY (id);


--
-- Name: playbooks playbooks_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.playbooks
    ADD CONSTRAINT playbooks_pkey PRIMARY KEY (id);


--
-- Name: response_actions response_actions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.response_actions
    ADD CONSTRAINT response_actions_pkey PRIMARY KEY (id);


--
-- Name: threats threats_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.threats
    ADD CONSTRAINT threats_pkey PRIMARY KEY (id);


--
-- Name: response_actions uq_playbook_step; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.response_actions
    ADD CONSTRAINT uq_playbook_step UNIQUE (playbook_id, step_number);


--
-- Name: threats uq_threat_indicator; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.threats
    ADD CONSTRAINT uq_threat_indicator UNIQUE (threat_type, threat_value);


--
-- Name: users users_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_email_key UNIQUE (email);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: users users_username_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_username_key UNIQUE (username);


--
-- Name: vulnerabilities vulnerabilities_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vulnerabilities
    ADD CONSTRAINT vulnerabilities_pkey PRIMARY KEY (id);


--
-- Name: ix_action_history_action_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_action_history_action_id ON public.action_history USING btree (action_id);


--
-- Name: ix_action_history_playbook_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_action_history_playbook_id ON public.action_history USING btree (playbook_id);


--
-- Name: ix_asset_history_asset_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_asset_history_asset_id ON public.asset_history USING btree (asset_id);


--
-- Name: ix_assets_criticality; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_assets_criticality ON public.assets USING btree (criticality);


--
-- Name: ix_assets_department; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_assets_department ON public.assets USING btree (department);


--
-- Name: ix_assets_ip_address; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_assets_ip_address ON public.assets USING btree (ip_address);


--
-- Name: ix_assets_name; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_assets_name ON public.assets USING btree (name);


--
-- Name: ix_incidents_asset_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_incidents_asset_id ON public.incidents USING btree (asset_id);


--
-- Name: ix_incidents_assigned_analyst_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_incidents_assigned_analyst_id ON public.incidents USING btree (assigned_analyst_id);


--
-- Name: ix_incidents_reporter_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_incidents_reporter_id ON public.incidents USING btree (reporter_id);


--
-- Name: ix_integration_outbox_source_service; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_integration_outbox_source_service ON public.integration_outbox USING btree (source_service);


--
-- Name: ix_investigation_notes_incident_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_investigation_notes_incident_id ON public.investigation_notes USING btree (incident_id);


--
-- Name: ix_logs_action; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_logs_action ON public.logs USING btree (action);


--
-- Name: ix_logs_original_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_logs_original_user_id ON public.logs USING btree (original_user_id);


--
-- Name: ix_logs_related_service; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_logs_related_service ON public.logs USING btree (related_service);


--
-- Name: ix_logs_severity; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_logs_severity ON public.logs USING btree (severity);


--
-- Name: ix_logs_timestamp; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_logs_timestamp ON public.logs USING btree ("timestamp");


--
-- Name: ix_logs_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_logs_user_id ON public.logs USING btree (user_id);


--
-- Name: ix_notifications_notification_type; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_notifications_notification_type ON public.notifications USING btree (notification_type);


--
-- Name: ix_notifications_severity; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_notifications_severity ON public.notifications USING btree (severity);


--
-- Name: ix_notifications_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_notifications_status ON public.notifications USING btree (status);


--
-- Name: ix_notifications_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_notifications_user_id ON public.notifications USING btree (user_id);


--
-- Name: ix_response_actions_playbook_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_response_actions_playbook_id ON public.response_actions USING btree (playbook_id);


--
-- Name: ix_threats_date_added; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_threats_date_added ON public.threats USING btree (date_added);


--
-- Name: ix_threats_severity; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_threats_severity ON public.threats USING btree (severity);


--
-- Name: ix_vulnerabilities_asset_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_vulnerabilities_asset_id ON public.vulnerabilities USING btree (asset_id);


--
-- Name: ix_vulnerabilities_cve_identifier; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_vulnerabilities_cve_identifier ON public.vulnerabilities USING btree (cve_identifier);


--
-- Name: ix_vulnerabilities_severity; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_vulnerabilities_severity ON public.vulnerabilities USING btree (severity);


--
-- Name: ix_vulnerabilities_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_vulnerabilities_status ON public.vulnerabilities USING btree (status);


--
-- Name: outbox_pending; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX outbox_pending ON public.integration_outbox USING btree (delivered_at, target);


--
-- Name: logs logs_no_update; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER logs_no_update BEFORE UPDATE ON public.logs FOR EACH ROW EXECUTE FUNCTION public.tamer_reject_log_update();


--
-- Name: action_history action_history_actor_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.action_history
    ADD CONSTRAINT action_history_actor_id_fkey FOREIGN KEY (actor_id) REFERENCES public.users(id) ON DELETE RESTRICT;


--
-- Name: asset_history asset_history_actor_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.asset_history
    ADD CONSTRAINT asset_history_actor_id_fkey FOREIGN KEY (actor_id) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: assets assets_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.assets
    ADD CONSTRAINT assets_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.users(id) ON DELETE RESTRICT;


--
-- Name: incidents incidents_asset_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.incidents
    ADD CONSTRAINT incidents_asset_id_fkey FOREIGN KEY (asset_id) REFERENCES public.assets(id) ON DELETE RESTRICT;


--
-- Name: incidents incidents_assigned_analyst_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.incidents
    ADD CONSTRAINT incidents_assigned_analyst_id_fkey FOREIGN KEY (assigned_analyst_id) REFERENCES public.users(id) ON DELETE RESTRICT;


--
-- Name: incidents incidents_reporter_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.incidents
    ADD CONSTRAINT incidents_reporter_id_fkey FOREIGN KEY (reporter_id) REFERENCES public.users(id) ON DELETE RESTRICT;


--
-- Name: investigation_notes investigation_notes_analyst_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.investigation_notes
    ADD CONSTRAINT investigation_notes_analyst_id_fkey FOREIGN KEY (analyst_id) REFERENCES public.users(id) ON DELETE RESTRICT;


--
-- Name: investigation_notes investigation_notes_incident_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.investigation_notes
    ADD CONSTRAINT investigation_notes_incident_id_fkey FOREIGN KEY (incident_id) REFERENCES public.incidents(id) ON DELETE RESTRICT;


--
-- Name: logs logs_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.logs
    ADD CONSTRAINT logs_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE RESTRICT;


--
-- Name: notifications notifications_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE RESTRICT;


--
-- Name: playbooks playbooks_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.playbooks
    ADD CONSTRAINT playbooks_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id) ON DELETE RESTRICT;


--
-- Name: response_actions response_actions_assigned_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.response_actions
    ADD CONSTRAINT response_actions_assigned_user_id_fkey FOREIGN KEY (assigned_user_id) REFERENCES public.users(id) ON DELETE RESTRICT;


--
-- Name: response_actions response_actions_playbook_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.response_actions
    ADD CONSTRAINT response_actions_playbook_id_fkey FOREIGN KEY (playbook_id) REFERENCES public.playbooks(id) ON DELETE CASCADE;


--
-- Name: vulnerabilities vulnerabilities_asset_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.vulnerabilities
    ADD CONSTRAINT vulnerabilities_asset_id_fkey FOREIGN KEY (asset_id) REFERENCES public.assets(id) ON DELETE RESTRICT;


--
-- PostgreSQL database dump complete
--

\unrestrict 3SmgIvYPIpszfXYiyAdKqlrxfScdrYMYA46CAvniiBHu6mNjyeCzg3vGGc9a8Gf

