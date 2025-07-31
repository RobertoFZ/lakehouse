-- Insert customers data
INSERT INTO sales.customers VALUES
(1, 'John Doe', 'john.doe@email.com', 'US', 'United States', TIMESTAMP '2024-01-15 10:30:00', 'active'),
(2, 'Jane Smith', 'jane.smith@email.com', 'CA', 'Canada', TIMESTAMP '2024-01-16 14:20:00', 'active'),
(3, 'Bob Johnson', 'bob.johnson@email.com', 'UK', 'United Kingdom', TIMESTAMP '2024-01-17 09:15:00', 'active'),
(4, 'Alice Brown', 'alice.brown@email.com', 'US', 'United States', TIMESTAMP '2024-01-18 16:45:00', 'inactive'),
(5, 'Charlie Wilson', 'charlie.wilson@email.com', 'AU', 'Australia', TIMESTAMP '2024-01-19 11:30:00', 'active'),
(6, 'Diana Davis', 'diana.davis@email.com', 'DE', 'Germany', TIMESTAMP '2024-01-20 13:20:00', 'active'),
(7, 'Edward Miller', 'edward.miller@email.com', 'FR', 'France', TIMESTAMP '2024-01-21 08:45:00', 'active'),
(8, 'Fiona Garcia', 'fiona.garcia@email.com', 'ES', 'Spain', TIMESTAMP '2024-01-22 15:10:00', 'active'),
(9, 'George Martinez', 'george.martinez@email.com', 'IT', 'Italy', TIMESTAMP '2024-01-23 12:30:00', 'inactive'),
(10, 'Helen Taylor', 'helen.taylor@email.com', 'JP', 'Japan', TIMESTAMP '2024-01-24 10:20:00', 'active');

-- Insert products data
INSERT INTO sales.products VALUES
(1, 'Laptop Pro', 'Electronics', 1299.99, 'High-performance laptop for professionals', true, TIMESTAMP '2024-01-01 00:00:00'),
(2, 'Smartphone X', 'Electronics', 799.99, 'Latest smartphone with advanced features', true, TIMESTAMP '2024-01-01 00:00:00'),
(3, 'Wireless Headphones', 'Electronics', 199.99, 'Noise-cancelling wireless headphones', true, TIMESTAMP '2024-01-01 00:00:00'),
(4, 'Coffee Maker', 'Home & Garden', 89.99, 'Automatic coffee maker with timer', true, TIMESTAMP '2024-01-01 00:00:00'),
(5, 'Yoga Mat', 'Sports', 29.99, 'Premium yoga mat for home workouts', true, TIMESTAMP '2024-01-01 00:00:00'),
(6, 'Running Shoes', 'Sports', 129.99, 'Comfortable running shoes for all terrains', false, TIMESTAMP '2024-01-01 00:00:00'),
(7, 'Bluetooth Speaker', 'Electronics', 149.99, 'Portable bluetooth speaker with deep bass', true, TIMESTAMP '2024-01-01 00:00:00'),
(8, 'Kitchen Knife Set', 'Home & Garden', 79.99, 'Professional kitchen knife set', true, TIMESTAMP '2024-01-01 00:00:00'),
(9, 'Fitness Tracker', 'Electronics', 199.99, 'Smart fitness tracker with heart rate monitor', true, TIMESTAMP '2024-01-01 00:00:00'),
(10, 'Backpack', 'Fashion', 59.99, 'Durable backpack for daily use', true, TIMESTAMP '2024-01-01 00:00:00');

-- Insert orders data
INSERT INTO sales.orders VALUES
(1, 1, 1, 1, 1299.99, DATE '2024-01-15', 'shipped', '123 Main St, New York, NY'),
(2, 1, 3, 2, 399.98, DATE '2024-01-16', 'delivered', '123 Main St, New York, NY'),
(3, 2, 2, 1, 799.99, DATE '2024-01-17', 'shipped', '456 Oak Ave, Toronto, ON'),
(4, 3, 4, 1, 89.99, DATE '2024-01-18', 'delivered', '789 Pine Rd, London, UK'),
(5, 4, 5, 1, 29.99, DATE '2024-01-19', 'cancelled', '321 Elm St, Los Angeles, CA'),
(6, 5, 7, 1, 149.99, DATE '2024-01-20', 'shipped', '654 Maple Dr, Sydney, AU'),
(7, 6, 8, 1, 79.99, DATE '2024-01-21', 'delivered', '987 Birch Ln, Berlin, DE'),
(8, 7, 9, 1, 199.99, DATE '2024-01-22', 'shipped', '147 Cedar Way, Paris, FR'),
(9, 8, 10, 1, 59.99, DATE '2024-01-23', 'delivered', '258 Spruce Ct, Madrid, ES'),
(10, 9, 1, 1, 1299.99, DATE '2024-01-24', 'cancelled', '369 Willow Pl, Rome, IT'),
(11, 10, 2, 1, 799.99, DATE '2024-01-25', 'shipped', '741 Aspen St, Tokyo, JP'),
(12, 1, 6, 1, 129.99, DATE '2024-01-26', 'shipped', '123 Main St, New York, NY'),
(13, 2, 3, 1, 199.99, DATE '2024-01-27', 'delivered', '456 Oak Ave, Toronto, ON'),
(14, 3, 4, 2, 179.98, DATE '2024-01-28', 'shipped', '789 Pine Rd, London, UK'),
(15, 5, 7, 1, 149.99, DATE '2024-01-29', 'delivered', '654 Maple Dr, Sydney, AU');

-- Insert user_behavior data
INSERT INTO analytics.user_behavior VALUES
(1, 'sess_001', '/home', 120, 'page_view', TIMESTAMP '2024-01-15 10:30:00', 'desktop'),
(1, 'sess_001', '/products', 180, 'page_view', TIMESTAMP '2024-01-15 10:32:00', 'desktop'),
(1, 'sess_001', '/products/1', 300, 'product_view', TIMESTAMP '2024-01-15 10:35:00', 'desktop'),
(1, 'sess_001', '/cart', 90, 'page_view', TIMESTAMP '2024-01-15 10:40:00', 'desktop'),
(1, 'sess_001', '/checkout', 240, 'purchase', TIMESTAMP '2024-01-15 10:44:00', 'desktop'),
(2, 'sess_002', '/home', 60, 'page_view', TIMESTAMP '2024-01-16 14:20:00', 'mobile'),
(2, 'sess_002', '/products', 120, 'page_view', TIMESTAMP '2024-01-16 14:21:00', 'mobile'),
(2, 'sess_002', '/products/2', 180, 'product_view', TIMESTAMP '2024-01-16 14:23:00', 'mobile'),
(2, 'sess_002', '/cart', 60, 'page_view', TIMESTAMP '2024-01-16 14:26:00', 'mobile'),
(2, 'sess_002', '/checkout', 180, 'purchase', TIMESTAMP '2024-01-16 14:29:00', 'mobile'),
(3, 'sess_003', '/home', 90, 'page_view', TIMESTAMP '2024-01-17 09:15:00', 'tablet'),
(3, 'sess_003', '/products', 150, 'page_view', TIMESTAMP '2024-01-17 09:16:30', 'tablet'),
(3, 'sess_003', '/products/4', 120, 'product_view', TIMESTAMP '2024-01-17 09:19:00', 'tablet'),
(3, 'sess_003', '/cart', 75, 'page_view', TIMESTAMP '2024-01-17 09:21:00', 'tablet'),
(3, 'sess_003', '/checkout', 210, 'purchase', TIMESTAMP '2024-01-17 09:24:30', 'tablet');

-- Insert metrics data
INSERT INTO analytics.metrics VALUES
(1, 'daily_active_users', 1250.0, DATE '2024-01-15', 'total', 'user_engagement'),
(2, 'daily_active_users', 1320.0, DATE '2024-01-16', 'total', 'user_engagement'),
(3, 'daily_active_users', 1180.0, DATE '2024-01-17', 'total', 'user_engagement'),
(4, 'daily_active_users', 1450.0, DATE '2024-01-18', 'total', 'user_engagement'),
(5, 'daily_active_users', 1390.0, DATE '2024-01-19', 'total', 'user_engagement'),
(6, 'conversion_rate', 0.025, DATE '2024-01-15', 'total', 'sales'),
(7, 'conversion_rate', 0.028, DATE '2024-01-16', 'total', 'sales'),
(8, 'conversion_rate', 0.022, DATE '2024-01-17', 'total', 'sales'),
(9, 'conversion_rate', 0.031, DATE '2024-01-18', 'total', 'sales'),
(10, 'conversion_rate', 0.029, DATE '2024-01-19', 'total', 'sales'),
(11, 'avg_session_duration', 180.5, DATE '2024-01-15', 'total', 'user_engagement'),
(12, 'avg_session_duration', 195.2, DATE '2024-01-16', 'total', 'user_engagement'),
(13, 'avg_session_duration', 165.8, DATE '2024-01-17', 'total', 'user_engagement'),
(14, 'avg_session_duration', 210.3, DATE '2024-01-18', 'total', 'user_engagement'),
(15, 'avg_session_duration', 188.7, DATE '2024-01-19', 'total', 'user_engagement');
