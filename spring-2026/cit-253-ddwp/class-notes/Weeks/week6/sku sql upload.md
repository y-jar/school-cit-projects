
---

```sql
-- phpMyAdmin SQL Dump
-- version 5.2.3-1.fc43
-- https://www.phpmyadmin.net/
--
-- Host: localhost
-- Generation Time: Feb 20, 2026 at 01:39 AM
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

--
-- Indexes for dumped tables
--

--
-- Indexes for table `sku`
--
ALTER TABLE `sku`
  ADD PRIMARY KEY (`sku_code`),
  ADD KEY `description_index` (`desc_1`,`desc_2`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
```
