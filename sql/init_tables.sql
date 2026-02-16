# SQL Initialization Script for Error Monitoring Agent

-- Create or verify logs_lambda table
CREATE TABLE IF NOT EXISTS public.logs_lambda (
    log_id bigserial,
    timestamp timestamptz not null default now(),
    type varchar(50) not null,
    function varchar(255),
    file varchar(500),
    err_type varchar(255),
    tags jsonb,
    lambda_function varchar(100) null,
    primary key(log_id,timestamp)
) partition by range(timestamp);

-- Create or verify logs_lambda_details table
CREATE TABLE IF NOT EXISTS public.logs_lambda_details (
    log_id bigserial primary key,
    messages text,
    stack_trace jsonb,
    extra jsonb
);

-- Create or verify tasks table
CREATE TABLE IF NOT EXISTS public.tasks (
    task_id          BIGSERIAL PRIMARY KEY,
    log_id           bigserial NOT NULL,
    analysis         JSONB NOT NULL,
    solution         JSONB NOT NULL,
    status           VARCHAR(50) NOT NULL DEFAULT 'pending',
    priority         VARCHAR(20) DEFAULT 'medium',
    created_by_agent VARCHAR(100) DEFAULT 'ai_agent',
    created_at       TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMP NOT NULL DEFAULT NOW(),
    model_used       VARCHAR(200),
    confidence_score NUMERIC(5,2)
);

-- Create indexes for faster queries
CREATE INDEX IF NOT EXISTS idx_logs_lambda_type_timestamp 
    ON public.logs_lambda(type, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_logs_lambda_err_type 
    ON public.logs_lambda(err_type);
CREATE INDEX IF NOT EXISTS idx_logs_lambda_function 
    ON public.logs_lambda(function);

CREATE INDEX IF NOT EXISTS idx_tasks_log_id 
    ON public.tasks(log_id);
CREATE INDEX IF NOT EXISTS idx_tasks_status 
    ON public.tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_priority 
    ON public.tasks(priority DESC, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_tasks_created_at 
    ON public.tasks(created_at DESC);

-- Create view for task statistics
CREATE OR REPLACE VIEW task_statistics AS
SELECT 
    status,
    COUNT(*) as count,
    AVG(confidence_score) as avg_confidence,
    MAX(created_at) as last_created,
    MIN(created_at) as first_created
FROM public.tasks
GROUP BY status;

-- Grant permissions to application user
GRANT SELECT ON public.logs_lambda TO postgres;
GRANT SELECT ON public.logs_lambda_details TO postgres;
GRANT SELECT, INSERT, UPDATE ON public.tasks TO postgres;
GRANT USAGE, SELECT ON SEQUENCE tasks_task_id_seq TO postgres;

-- Display completion message
\echo 'Initialization complete! Tables and indexes created/verified.'
