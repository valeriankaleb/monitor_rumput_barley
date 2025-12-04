-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 03, 2025 at 08:16 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `smart_farming_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `sensor`
--

CREATE TABLE `sensor` (
  `id` int(11) NOT NULL,
  `dev_eui` varchar(16) NOT NULL,
  `name` varchar(50) NOT NULL,
  `status` enum('active','warning','dead') DEFAULT 'active',
  `last_active` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `sensor`
--

INSERT INTO `sensor` (`id`, `dev_eui`, `name`, `status`, `last_active`) VALUES
(1, '005AADD1', 'DevEUI 1', 'dead', '2025-12-04 21:00:00'),
(2, '005AADD2', 'DevEUI 2', 'dead', '2025-12-04 21:05:00'),
(3, '005AADD3', 'DevEUI 3', 'active', '2025-12-04 21:10:00'),
(4, '005AADD4', 'DevEUI 4', 'dead', '2025-12-04 16:00:00'),
(5, '005AADD5', 'DevEUI 5', 'active', '2025-12-04 16:05:00'),
(6, '005AADD6', 'DevEUI 6', 'dead', '2025-12-04 18:00:00'),
(7, '005AADD7', 'DevEUI 7', 'dead', '2025-12-04 18:05:00'),
(8, '005AADD8', 'DevEUI 8', 'dead', '2025-12-04 18:10:00'),
(9, '005AADD9', 'DevEUI 9', 'dead', '2025-12-04 18:15:00'),
(10, '005AADDA', 'DevEUI 10', 'dead', '2025-12-04 20:00:00'),
(11, '005AADDB', 'DevEUI 11', 'dead', '2025-12-04 20:05:00'),
(12, '005AADDC', 'DevEUI 12', 'dead', '2025-12-04 20:10:00'),
(13, '005AADDD', 'DevEUI 13', 'dead', '2025-12-04 21:20:00'),
(14, '005AADDE', 'DevEUI 14', 'dead', '2025-12-04 21:15:00');

-- --------------------------------------------------------

--
-- Table structure for table `sensor_log`
--

CREATE TABLE `sensor_log` (
  `id` bigint(20) NOT NULL,
  `sensor_id` int(11) NOT NULL,
  `recorded_at` datetime DEFAULT current_timestamp(),
  `bat_v` float DEFAULT NULL,
  `ph_water` float DEFAULT NULL,
  `ec_tds` float DEFAULT NULL,
  `temp_water` float DEFAULT NULL,
  `do` float DEFAULT NULL,
  `temp_udara` float DEFAULT NULL,
  `humid` float DEFAULT NULL,
  `light` float DEFAULT NULL,
  `co2_level` float DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `sensor_log`
--

INSERT INTO `sensor_log` (`id`, `sensor_id`, `recorded_at`, `bat_v`, `ph_water`, `ec_tds`, `temp_water`, `do`, `temp_udara`, `humid`, `light`, `co2_level`) VALUES
(174, 1, '2025-12-04 08:00:00', 16.2, 6.5, 1200, 24.5, 8.5, 27, 65, 1500, 400),
(175, 2, '2025-12-04 08:05:00', 16.1, 6.4, 1195, 24.2, 8.6, 26.8, 64.5, 1510, 410),
(176, 3, '2025-12-04 08:10:00', 16.3, 6.6, 1205, 24.8, 8.4, 27.2, 66, 1490, 390),
(177, 4, '2025-12-04 08:15:00', 16, 6.5, 1190, 24.1, 8.7, 26.5, 65.5, 1520, 405),
(178, 5, '2025-12-04 08:20:00', 16.4, 6.3, 1210, 25, 8.3, 27.5, 63, 1480, 420),
(179, 6, '2025-12-04 09:00:00', 15.5, 6.8, 1250, 26, 7.8, 28.5, 60, 1600, 450),
(180, 7, '2025-12-04 09:05:00', 15.2, 6.9, 1100, 23.5, 7.5, 29, 58, 1650, 460),
(181, 8, '2025-12-04 09:10:00', 15, 5.8, 1280, 26.5, 7.2, 29.5, 55, 1700, 440),
(182, 9, '2025-12-04 09:15:00', 14.8, 7, 1050, 23, 7, 30, 50, 1750, 480),
(183, 10, '2025-12-04 12:00:00', 13.5, 7.5, 1350, 28, 6.5, 31, 45, 2000, 600),
(184, 11, '2025-12-04 12:05:00', 13.2, 5.2, 950, 28.5, 6.2, 32, 40, 2100, 650),
(185, 12, '2025-12-04 12:10:00', 13, 7.8, 1400, 29, 5.8, 33, 35, 2200, 700),
(186, 1, '2025-12-04 21:00:00', 10.5, 7, 1100, -2.5, 9, -5, 40, 0, 350),
(187, 2, '2025-12-04 21:05:00', 10.2, 6.8, 1150, -1, 8.8, -3.5, 42, 0, 360),
(188, 3, '2025-12-04 21:10:00', 9.5, 4, 0, -5, 0, -10, 10, 0, 300),
(189, 14, '2025-12-04 21:15:00', 11, 7.2, 1200, 0.5, 8.5, -1.5, 50, 0, 380),
(190, 13, '2025-12-04 21:20:00', 10, 6.5, 1180, -3.2, 9.2, -8, 20, 0, 340),
(191, 4, '2025-12-04 16:00:00', 0, 0, 0, 0, 0, 0, 0, 0, 0),
(192, 5, '2025-12-04 16:05:00', 5, 0, 0, 0, 0, 0, 0, 0, 0),
(193, 6, '2025-12-04 18:00:00', 15.8, 6.2, 1180, 25.5, 8, 27.8, 62, 1400, 410),
(194, 7, '2025-12-04 18:05:00', 12.5, 5.5, 1500, 30, 5, 34, 40, 2500, 800),
(195, 8, '2025-12-04 18:10:00', 16, 6.7, 1220, 24.9, 8.1, 28, 61, 1450, 430),
(196, 9, '2025-12-04 18:15:00', 11.5, 8.5, 1100, 26, 6, 29, 55, 1600, 500),
(197, 10, '2025-12-04 20:00:00', 14.5, 6.5, 1200, 25, 8.2, 26, 70, 0, 450),
(198, 11, '2025-12-04 20:05:00', 14.4, 6.6, 1210, 24.8, 8, 25.8, 72, 0, 460),
(199, 12, '2025-12-04 20:10:00', 14.2, 6.4, 1190, 24.5, 7.8, 25.5, 75, 0, 440),
(200, 13, '2025-12-04 20:15:00', 10, 3, 2500, 36, 1, 40, 15, 0, 1500),
(201, 14, '2025-12-04 20:20:00', 16.1, 6.5, 1205, 25.2, 8.4, 26.5, 68, 0, 420);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `sensor`
--
ALTER TABLE `sensor`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `dev_eui` (`dev_eui`);

--
-- Indexes for table `sensor_log`
--
ALTER TABLE `sensor_log`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_sensor` (`sensor_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `sensor`
--
ALTER TABLE `sensor`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=15;

--
-- AUTO_INCREMENT for table `sensor_log`
--
ALTER TABLE `sensor_log`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=202;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `sensor_log`
--
ALTER TABLE `sensor_log`
  ADD CONSTRAINT `fk_sensor` FOREIGN KEY (`sensor_id`) REFERENCES `sensor` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
