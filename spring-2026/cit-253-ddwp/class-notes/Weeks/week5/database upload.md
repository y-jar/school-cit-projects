yep
```sql
-- phpMyAdmin SQL Dump
-- version 5.2.3-1.fc43
-- https://www.phpmyadmin.net/
--
-- Host: localhost
-- Generation Time: Feb 16, 2026 at 04:43 PM
-- Server version: 10.11.15-MariaDB
-- PHP Version: 8.4.17

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `pjones0297`
--

-- --------------------------------------------------------

--
-- Table structure for table `contact`
--

CREATE TABLE `contact` (
  `contact_id` bigint(20) UNSIGNED NOT NULL,
  `name_first` varchar(60) NOT NULL,
  `name_middle` varchar(60) NOT NULL,
  `name_last` varchar(60) NOT NULL,
  `title` varchar(55) NOT NULL,
  `organization` varchar(55) NOT NULL,
  `address_1` varchar(60) NOT NULL,
  `address_2` varchar(60) DEFAULT NULL,
  `city` varchar(60) NOT NULL,
  `state` char(2) NOT NULL DEFAULT 'KY',
  `postal_code` char(10) NOT NULL,
  `phone_land` varchar(40) NOT NULL,
  `phone_cell` varchar(40) NOT NULL,
  `phone_fax` varchar(40) NOT NULL,
  `email` varchar(255) NOT NULL,
  `web_site` varchar(255) NOT NULL,
  `notes` varchar(255) NOT NULL COMMENT 'Internal use only'
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci COMMENT='contacts';

--
-- Dumping data for table `contact`
--

INSERT INTO `contact` (`contact_id`, `name_first`, `name_middle`, `name_last`, `title`, `organization`, `address_1`, `address_2`, `city`, `state`, `postal_code`, `phone_land`, `phone_cell`, `phone_fax`, `email`, `web_site`, `notes`) VALUES
(1, 'James', 'A', 'Smith', 'Manager', 'Acme Corp', '123 Main St', NULL, 'Cynthiana', 'KY', '41031', '555-0101', '555-0202', '555-0303', 'james@example.com', 'www.acme.com', 'Initial lead'),
(2, 'Sarah', 'B', 'Miller', 'Owner', 'Miller Ltd', '456 Oak Rd', NULL, 'Columbus', 'OH', '43085', '555-0404', '555-0505', '555-0606', 'sarah@example.com', 'www.miller.com', 'VIP'),
(3, 'Robert', 'C', 'Wilson', 'Buyer', 'Global Inc', '789 Pine Ln', NULL, 'Richmond', 'VA', '23173', '555-0707', '555-0808', '555-0909', 'rob@example.com', 'www.global.com', ''),
(4, 'Linda', 'D', 'Taylor', 'Director', 'Tech Sol', '321 Elm St', NULL, 'Indianapolis', 'IN', '46201', '555-1010', '555-1111', '555-1212', 'linda@example.com', 'www.tech.com', 'Check back'),
(5, 'Michael', 'E', 'Brown', 'Staff', 'Brown Co', '654 Maple Dr', NULL, 'Lexington', 'KY', '40502', '555-1313', '555-1414', '555-1515', 'mike@example.com', 'www.brown.com', ''),
(6, 'Emily', 'F', 'Davis', 'VP', 'Davis Group', '987 Cedar Ct', NULL, 'Cincinnati', 'OH', '45201', '555-1616', '555-1717', '555-1818', 'emily@example.com', 'www.davis.com', 'Partner'),
(7, 'David', 'G', 'White', 'Consultant', 'White Associates', '159 Birch Blvd', NULL, 'Roanoke', 'VA', '24001', '555-1919', '555-2020', '555-2121', 'david@example.com', 'www.white.com', ''),
(8, 'Jessica', 'H', 'Moore', 'Clerk', 'Retail Hub', '753 Walnut Ave', NULL, 'Fort Wayne', 'IN', '46706', '555-2222', '555-2323', '555-2424', 'jess@example.com', 'www.retail.com', ''),
(9, 'Kevin', 'I', 'Clark', 'Rep', 'Sales Force', '852 Spruce Dr', NULL, 'Louisville', 'KY', '40201', '555-2525', '555-2626', '555-2727', 'kevin@example.com', 'www.sales.com', 'New contact'),
(10, 'Laura', 'J', 'Hall', 'Analyst', 'Hall Research', '951 Aspen Way', NULL, 'Cleveland', 'OH', '44101', '555-2828', '555-2929', '555-3030', 'laura@example.com', 'www.hall.com', '');

-- --------------------------------------------------------

--
-- Table structure for table `sku`
--

CREATE TABLE `sku` (
  `sku_code` char(40) NOT NULL,
  `desc_1` char(30) NOT NULL,
  `desc_2` char(30) NOT NULL,
  `wt_uom` char(3) DEFAULT NULL,
  `wt` decimal(10,4) DEFAULT NULL,
  `sale_uom` char(3) DEFAULT NULL,
  `list_price` decimal(10,4) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

--
-- Dumping data for table `sku`
--

INSERT INTO `sku` (`sku_code`, `desc_1`, `desc_2`, `wt_uom`, `wt`, `sale_uom`, `list_price`) VALUES
('GEAR-05', 'Work Boots', 'Steel Toe Brown', 'PR', 3.0000, 'PR', 85.0000),
('IND-100', 'Industrial Bolt', 'Grade 8 Steel', 'LBS', 0.2500, 'EA', 2.5000),
('SAFE-10', 'Hard Hat', 'High-Vis Yellow', 'OZ', 14.0000, 'EA', 19.5000),
('TOOL-50', 'Power Saw', 'Circular 7-inch', 'LBS', 8.5000, 'EA', 129.9900);

-- --------------------------------------------------------

--
-- Table structure for table `state_demo`
--

CREATE TABLE `state_demo` (
  `state_code` char(2) NOT NULL,
  `state_name` char(15) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

--
-- Dumping data for table `state_demo`
--

INSERT INTO `state_demo` (`state_code`, `state_name`) VALUES
('IN', 'Indiana'),
('KY', 'Kentucky'),
('OH', 'Ohio'),
('VA', 'Virginia');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `contact`
--
ALTER TABLE `contact`
  ADD PRIMARY KEY (`contact_id`),
  ADD KEY `fk_state` (`state`);

--
-- Indexes for table `sku`
--
ALTER TABLE `sku`
  ADD PRIMARY KEY (`sku_code`),
  ADD KEY `description_index` (`desc_1`,`desc_2`);

--
-- Indexes for table `state_demo`
--
ALTER TABLE `state_demo`
  ADD PRIMARY KEY (`state_code`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `contact`
--
ALTER TABLE `contact`
  MODIFY `contact_id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `contact`
--
ALTER TABLE `contact`
  ADD CONSTRAINT `fk_state` FOREIGN KEY (`state`) REFERENCES `state_demo` (`state_code`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
```