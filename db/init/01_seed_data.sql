-- Seed data for development
-- Note: Passwords are hashed as 'admin123' and 'lawyer123'

-- Insert users
INSERT INTO users (email, hashed_password, first_name, last_name, role, is_active, created_at) VALUES
('admin@lawfirm.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', 'Admin', 'User', 'admin', true, NOW()),
('partner@lawfirm.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', 'Jane', 'Partner', 'partner', true, NOW()),
('associate@lawfirm.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', 'John', 'Associate', 'associate', true, NOW()),
('paralegal@lawfirm.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', 'Sarah', 'Paralegal', 'paralegal', true, NOW());

-- Insert lawyer profiles
INSERT INTO lawyers (user_id, bar_number, specialization, hourly_rate, years_experience, bio, cases_active_count, cases_total_count, win_rate, created_at) VALUES
(2, 'BAR-2005-001', 'Corporate Law', 45000, 18, 'Senior partner specializing in M&A and corporate governance', 12, 245, 85, NOW()),
(3, 'BAR-2015-042', 'Civil Litigation', 27500, 8, 'Associate focusing on contract disputes and civil litigation', 8, 67, 72, NOW());

-- Insert clients
INSERT INTO clients (name, client_type, email, phone, address, city, state, zip_code, conflict_check_status, engagement_letter_signed, notes, created_at, updated_at) VALUES
('Acme Corporation', 'corporate', 'legal@acme.com', '555-0101', '123 Business Ave', 'New York', 'NY', '10001', 'cleared', true, 'Long-term corporate client', NOW(), NOW()),
('John Smith', 'individual', 'john.smith@email.com', '555-0102', '456 Residential St', 'Los Angeles', 'CA', '90001', 'cleared', true, 'Personal injury case', NOW(), NOW()),
('TechStart Inc', 'corporate', 'legal@techstart.io', '555-0103', '789 Innovation Blvd', 'San Francisco', 'CA', '94105', 'pending', false, 'Startup requiring IP protection', NOW(), NOW()),
('Maria Garcia', 'individual', 'maria.g@email.com', '555-0104', '321 Family Lane', 'Miami', 'FL', '33101', 'cleared', true, 'Family law matter', NOW(), NOW()),
('Global Shipping Ltd', 'corporate', 'legal@globalship.com', '555-0105', '555 Port Authority Way', 'Seattle', 'WA', '98101', 'cleared', true, 'Maritime law client', NOW(), NOW());

-- Insert cases
INSERT INTO cases (case_number, title, description, case_type, status, priority_level, open_date, client_id, assigned_lawyer_id, court_jurisdiction, judge_name, financial_value, opposing_party_name, opposing_counsel_name, predicted_outcome, win_probability, risk_score, tags, created_at, updated_at) VALUES
('CASE-2026-00001', 'Smith v. MegaCorp Industries', 'Breach of contract dispute regarding software licensing agreement', 'contract', 'active', 'high', NOW() - INTERVAL '45 days', 2, 2, 'U.S. District Court, S.D.N.Y.', 'Hon. Sarah Johnson', 2500000, 'MegaCorp Industries', 'Dewey & Cheatham LLP', 'favorable_settlement', 75.5, 35, ARRAY['software', 'licensing', 'breach'], NOW(), NOW()),
('CASE-2026-00002', 'Acme Corp Merger Review', 'Regulatory review of proposed merger with Beta Technologies', 'corporate', 'pending', 'urgent', NOW() - INTERVAL '30 days', 1, 1, 'SEC', NULL, 50000000, 'Federal Trade Commission', 'DOJ Antitrust Division', NULL, NULL, NULL, ARRAY['merger', 'antitrust', 'regulatory'], NOW(), NOW()),
('CASE-2026-00003', 'Garcia Family Trust Establishment', 'Creation of family trust and estate planning documents', 'family', 'active', 'medium', NOW() - INTERVAL '14 days', 4, 1, 'Miami-Dade County Probate Court', NULL, 50000, NULL, NULL, NULL, NULL, NULL, ARRAY['estate', 'trust', 'family'], NOW(), NOW()),
('CASE-2026-00004', 'TechStart IP Portfolio Review', 'Comprehensive review and filing of patent applications', 'intellectual_property', 'discovery', 'high', NOW() - INTERVAL '60 days', 3, 2, 'USPTO', NULL, 150000, NULL, NULL, NULL, NULL, NULL, ARRAY['patent', 'ip', 'technology'], NOW(), NOW()),
('CASE-2026-00005', 'Global Shipping v. Port Authority', 'Dispute over harbor fees and access rights', 'civil', 'negotiation', 'medium', NOW() - INTERVAL '90 days', 5, 1, 'U.S. District Court, W.D. WA', 'Hon. Michael Chen', 1200000, 'Seattle Port Authority', 'Harborside Legal Group', 'trial_win', 65.0, 45, ARRAY['maritime', 'fees', 'access'], NOW(), NOW()),
('CASE-2026-00006', 'People v. Johnson', 'Criminal defense for white-collar fraud allegations', 'criminal', 'discovery', 'urgent', NOW() - INTERVAL '20 days', 2, 2, 'Superior Court of California', 'Hon. Patricia Williams', 0, 'State of California', 'District Attorney Office', NULL, NULL, NULL, ARRAY['criminal', 'fraud', 'defense'], NOW(), NOW()),
('CASE-2026-00007', 'Acme Corp Employment Dispute', 'Wrongful termination claim from former executive', 'employment', 'active', 'high', NOW() - INTERVAL '50 days', 1, 2, 'California Superior Court', NULL, 800000, 'Robert Williams', 'Employment Justice LLP', 'settled', 80.0, 30, ARRAY['employment', 'termination', 'executive'], NOW(), NOW()),
('CASE-2026-00008', 'TechStart v. CopyCat Inc', 'Copyright infringement and trade secret misappropriation', 'intellectual_property', 'active', 'urgent', NOW() - INTERVAL '25 days', 3, 1, 'U.S. District Court, N.D. CA', 'Hon. David Park', 5000000, 'CopyCat Inc', 'BigLaw Associates', NULL, NULL, NULL, ARRAY['copyright', 'trade_secret', 'infringement'], NOW(), NOW());

-- Insert case events
INSERT INTO case_events (case_id, event_type, title, description, event_date, created_by, created_at) VALUES
(1, 'hearing', 'Motion Hearing', 'Hearing on motion to dismiss', NOW() + INTERVAL '7 days', 2, NOW()),
(2, 'filing', 'Merger Filing Deadline', 'Submit HSR filing to FTC', NOW() + INTERVAL '3 days', 1, NOW()),
(4, 'discovery_deadline', 'Document Production Due', 'Complete document production per schedule', NOW() + INTERVAL '14 days', 3, NOW()),
(6, 'court_deadline', 'Arraignment', 'Client arraignment on charges', NOW() + INTERVAL '2 days', 2, NOW()),
(8, 'hearing', 'Preliminary Injunction Hearing', 'Hearing on motion for preliminary injunction', NOW() + INTERVAL '21 days', 1, NOW());

-- Insert legal precedents (sample)
INSERT INTO legal_precedents (case_citation, case_name, jurisdiction, court_level, decision_date, year, summary, holding, practice_area, legal_topics, outcome, source, created_at) VALUES
('450 U.S. 175 (1981)', 'Upjohn Co. v. United States', 'Federal', 'U.S. Supreme Court', '1981-01-01', 1981, 'Attorney-client privilege extends to communications between company lawyers and employees', 'The attorney-client privilege protects confidential communications made by company employees to counsel', 'corporate', ARRAY['attorney-client privilege', 'corporate counsel'], 'favorable', 'CourtListener', NOW()),
('391 U.S. 123 (1968)', 'Terry v. Ohio', 'Federal', 'U.S. Supreme Court', '1968-01-01', 1968, 'Established the stop and frisk standard for police encounters', 'Police may stop and frisk a person based on reasonable suspicion', 'criminal', ARRAY['constitutional law', 'search and seizure', ' Fourth Amendment'], 'favorable', 'CourtListener', NOW()),
('159 F.R.D. 318 (E.D. Pa. 1994)', 'In re Domestic Air Transportation Antitrust Litigation', 'E.D. Pennsylvania', 'District Court', '1994-01-01', 1994, 'Standards for protective orders in complex litigation', 'Established framework for protective orders in antitrust cases', 'civil', ARRAY['discovery', 'protective orders'], 'favorable', 'Caselaw Access Project', NOW());
