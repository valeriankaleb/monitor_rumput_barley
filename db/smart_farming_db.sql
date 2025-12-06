-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 05, 2025 at 09:45 AM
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
  `nitrogen` float DEFAULT NULL,
  `phosphorus` float DEFAULT NULL,
  `potassium_mg` float DEFAULT NULL,
  `temp_water` float DEFAULT NULL,
  `humidity` float DEFAULT NULL,
  `conductivity` float DEFAULT NULL,
  `fertility_mg` float DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `sensor_log`
--

INSERT INTO `sensor_log` (`id`, `sensor_id`, `recorded_at`, `bat_v`, `ph_water`, `nitrogen`, `phosphorus`, `potassium_mg`, `temp_water`, `humidity`, `conductivity`, `fertility_mg`) VALUES
(202, 1, '2025-12-04 20:55:00', 0, 6.5, 120, 45, 180, 24.5, 75, 1.2, 100),
(203, 2, '2025-12-04 21:00:00', 5.2, 6.2, 115, 42, 175, 24.8, 76.5, 1.3, 110),
(204, 3, '2025-12-04 21:08:00', 16.383, 6.8, 130, 50, 190, 25, 70.2, 1.5, 125),
(205, 4, '2025-12-04 15:55:00', 8.2, 5.9, 110, 38, 160, 26.5, 65, 1.1, 95),
(206, 5, '2025-12-04 16:04:00', 15.5, 6.4, 125, 48, 185, 25.5, 72, 1.4, 120),
(207, 6, '2025-12-04 17:55:00', 1.2, 6.1, 118, 40, 170, 24.2, 78, 1.2, 105),
(208, 7, '2025-12-04 18:00:00', 16.1, 6.3, 122, 44, 178, 24.3, 77.5, 1.3, 108),
(209, 8, '2025-12-04 18:05:00', 0, 6, 112, 39, 165, 24.9, 74, 1.1, 98),
(210, 9, '2025-12-04 18:10:00', 12.4, 6.6, 128, 46, 182, 25.1, 71.5, 1.4, 118),
(211, 10, '2025-12-04 19:55:00', 16.42, 6.7, 126, 47, 188, 25.2, 73, 1.5, 122),
(212, 11, '2025-12-04 20:00:00', 3.5, 5.8, 108, 36, 155, 26, 68, 1, 90),
(213, 12, '2025-12-04 20:05:00', 16.35, 6.9, 135, 52, 195, 24, 80, 1.6, 130),
(214, 13, '2025-12-04 21:15:00', 7.8, 6.5, 121, 43, 176, 24.6, 76, 1.3, 109),
(215, 14, '2025-12-04 21:10:00', 1.5, 6.2, 116, 41, 172, 24.7, 75.5, 1.2, 106);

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
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=216;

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
