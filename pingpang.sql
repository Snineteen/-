-- MySQL dump 10.13  Distrib 8.0.39, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: pingpang
-- ------------------------------------------------------
-- Server version	8.0.39

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `bookings`
--

DROP TABLE IF EXISTS `bookings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `bookings` (
  `id` int NOT NULL AUTO_INCREMENT,
  `student_id` int NOT NULL,
  `course_id` int NOT NULL,
  `booking_time` datetime DEFAULT NULL,
  `status` varchar(20) DEFAULT NULL,
  `cost` decimal(10,2) NOT NULL,
  `cancelled_at` datetime DEFAULT NULL,
  `cancel_reason` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `student_id` (`student_id`),
  KEY `course_id` (`course_id`),
  CONSTRAINT `bookings_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `student_profiles` (`id`),
  CONSTRAINT `bookings_ibfk_2` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `bookings`
--

/*!40000 ALTER TABLE `bookings` DISABLE KEYS */;
INSERT INTO `bookings` VALUES (1,1,1,'2025-09-18 08:30:00','completed',200.00,NULL,NULL),(2,3,1,'2025-09-18 09:00:00','completed',200.00,NULL,NULL),(3,2,2,'2025-09-18 10:00:00','completed',150.00,NULL,NULL),(4,7,3,'2025-09-19 08:30:00','completed',200.00,NULL,NULL),(5,5,3,'2025-09-19 09:00:00','completed',200.00,NULL,NULL),(6,4,4,'2025-09-19 10:00:00','completed',80.00,NULL,NULL),(7,8,4,'2025-09-19 10:30:00','completed',80.00,NULL,NULL),(8,5,5,'2025-09-20 08:30:00','completed',150.00,NULL,NULL),(9,1,6,'2025-09-21 09:00:00','confirmed',200.00,NULL,NULL),(10,7,6,'2025-09-21 09:30:00','confirmed',200.00,NULL,NULL),(11,3,7,'2025-09-21 10:00:00','confirmed',150.00,NULL,NULL),(12,6,9,'2025-09-21 14:00:00','confirmed',80.00,NULL,NULL),(13,9,5,'2025-09-20 08:00:00','cancelled',150.00,'2025-09-21 10:00:00','临时有事'),(14,10,4,'2025-09-19 15:00:00','cancelled',80.00,'2025-09-20 08:00:00','身体不适');
/*!40000 ALTER TABLE `bookings` ENABLE KEYS */;

--
-- Table structure for table `campus`
--

DROP TABLE IF EXISTS `campus`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `campus` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `address` varchar(255) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `description` text,
  `table_count` int DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `campus`
--

/*!40000 ALTER TABLE `campus` DISABLE KEYS */;
INSERT INTO `campus` VALUES (1,'总部校区','北京市朝阳区体育馆路1号','010-12345678','乒乓球培训总部校区，设施齐全',10,'2025-01-15 08:00:00'),(2,'海淀分校','北京市海淀区中关村大街100号','010-87654321','海淀区分校，靠近高校区域',8,'2025-02-01 09:00:00'),(3,'西城分校','北京市西城区西单北大街50号','010-11223344','西城区分校，交通便利',6,'2025-03-01 10:00:00'),(4,'东城分校','北京市东城区王府井大街88号','010-55667788','东城区分校，位于市中心',12,'2025-04-01 11:00:00');
/*!40000 ALTER TABLE `campus` ENABLE KEYS */;

--
-- Table structure for table `cancel_records`
--

DROP TABLE IF EXISTS `cancel_records`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cancel_records` (
  `id` int NOT NULL AUTO_INCREMENT,
  `student_id` int NOT NULL,
  `cancel_date` date NOT NULL,
  `month_year` varchar(7) NOT NULL,
  `booking_id` int DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `student_id` (`student_id`),
  KEY `booking_id` (`booking_id`),
  CONSTRAINT `cancel_records_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `student_profiles` (`id`),
  CONSTRAINT `cancel_records_ibfk_2` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cancel_records`
--

/*!40000 ALTER TABLE `cancel_records` DISABLE KEYS */;
INSERT INTO `cancel_records` VALUES (1,9,'2025-09-21','2025-09',13,'2025-09-21 10:00:00'),(2,10,'2025-09-20','2025-09',14,'2025-09-20 08:00:00'),(3,1,'2025-08-15','2025-08',NULL,'2025-08-15 14:00:00'),(4,3,'2025-08-20','2025-08',NULL,'2025-08-20 16:00:00'),(5,5,'2025-07-10','2025-07',NULL,'2025-07-10 11:00:00');
/*!40000 ALTER TABLE `cancel_records` ENABLE KEYS */;

--
-- Table structure for table `coach_profiles`
--

DROP TABLE IF EXISTS `coach_profiles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `coach_profiles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `level` varchar(20) NOT NULL,
  `hourly_rate` decimal(10,2) NOT NULL,
  `experience_years` int DEFAULT NULL,
  `speciality` varchar(255) DEFAULT NULL,
  `achievements` text,
  `photo_url` varchar(255) DEFAULT NULL,
  `student_count` int DEFAULT NULL,
  `max_students` int DEFAULT NULL,
  `total_hours` int DEFAULT NULL,
  `rating` decimal(3,2) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `coach_profiles_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `coach_profiles`
--

/*!40000 ALTER TABLE `coach_profiles` DISABLE KEYS */;
INSERT INTO `coach_profiles` VALUES (1,3,'senior',200.00,8,'正手攻球、反手推挡、发球技术','2023年北京市乒乓球教练员比赛第一名',NULL,15,20,1200,4.80,'2025-02-01 10:00:00'),(2,4,'intermediate',150.00,5,'基础训练、步法训练','2022年海淀区乒乓球比赛第二名',NULL,12,20,800,4.60,'2025-02-05 11:00:00'),(3,5,'senior',200.00,10,'削球技术、弧圈球技术','前国家二队队员，多次获得省级比赛冠军',NULL,18,20,1500,4.90,'2025-02-10 12:00:00'),(4,6,'junior',80.00,2,'儿童启蒙、基础动作','体育学院乒乓球专业毕业',NULL,8,20,300,4.30,'2025-02-15 13:00:00'),(5,7,'intermediate',150.00,6,'战术训练、比赛指导','多年青少年培训经验',NULL,10,20,900,4.50,'2025-02-20 14:00:00'),(6,8,'junior',80.00,1,'基础教学','新入职教练',NULL,0,20,0,0.00,'2025-09-20 15:00:00');
/*!40000 ALTER TABLE `coach_profiles` ENABLE KEYS */;

--
-- Table structure for table `courses`
--

DROP TABLE IF EXISTS `courses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `courses` (
  `id` int NOT NULL AUTO_INCREMENT,
  `campus_id` int NOT NULL,
  `coach_id` int NOT NULL,
  `title` varchar(100) NOT NULL,
  `description` text,
  `course_date` date NOT NULL,
  `start_time` time NOT NULL,
  `end_time` time NOT NULL,
  `table_number` int DEFAULT NULL,
  `status` varchar(20) DEFAULT NULL,
  `max_students` int DEFAULT NULL,
  `current_students` int DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `campus_id` (`campus_id`),
  KEY `coach_id` (`coach_id`),
  CONSTRAINT `courses_ibfk_1` FOREIGN KEY (`campus_id`) REFERENCES `campus` (`id`),
  CONSTRAINT `courses_ibfk_2` FOREIGN KEY (`coach_id`) REFERENCES `coach_profiles` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `courses`
--

/*!40000 ALTER TABLE `courses` DISABLE KEYS */;
INSERT INTO `courses` VALUES (1,1,1,'正手攻球基础训练','学习正手攻球的基本动作和要领','2025-09-20','09:00:00','10:00:00',1,'completed',2,2,'2025-09-15 08:00:00'),(2,1,2,'反手推挡练习','反手推挡技术训练','2025-09-20','10:30:00','11:30:00',2,'completed',1,1,'2025-09-15 08:30:00'),(3,2,3,'弧圈球技术','学习弧圈球的拉球技术','2025-09-21','14:00:00','15:00:00',1,'completed',2,2,'2025-09-16 09:00:00'),(4,1,4,'儿童启蒙课程','乒乓球基础动作教学','2025-09-21','16:00:00','17:00:00',3,'completed',3,2,'2025-09-16 09:30:00'),(5,3,5,'战术训练','比赛战术和策略训练','2025-09-22','09:00:00','10:00:00',1,'completed',2,1,'2025-09-17 10:00:00'),(6,1,1,'高级技术训练','高难度技术动作练习','2025-09-23','09:00:00','10:00:00',1,'booked',2,2,'2025-09-18 08:00:00'),(7,2,2,'基础步法训练','乒乓球基础步法练习','2025-09-23','10:30:00','11:30:00',2,'booked',1,1,'2025-09-18 08:30:00'),(8,1,3,'削球技术专项','削球技术深度训练','2025-09-23','14:00:00','15:00:00',2,'available',2,0,'2025-09-18 09:00:00'),(9,3,4,'少儿兴趣班','培养儿童对乒乓球的兴趣','2025-09-23','16:00:00','17:00:00',1,'booked',3,1,'2025-09-18 09:30:00'),(10,4,5,'比赛模拟训练','模拟比赛环境训练','2025-09-23','19:00:00','20:00:00',3,'available',2,0,'2025-09-18 10:00:00'),(11,1,1,'发球技术专项','各种发球技术训练','2025-09-24','09:00:00','10:00:00',1,'available',2,0,'2025-09-19 08:00:00'),(12,2,2,'接发球训练','接发球技术和判断','2025-09-24','10:30:00','11:30:00',2,'available',1,0,'2025-09-19 08:30:00'),(13,1,3,'多球训练','多球练习提高手感','2025-09-25','14:00:00','15:00:00',1,'available',2,0,'2025-09-19 09:00:00'),(14,3,4,'基础动作纠正','纠正错误动作','2025-09-25','16:00:00','17:00:00',2,'available',3,0,'2025-09-19 09:30:00'),(15,4,5,'体能训练','乒乓球专项体能训练','2025-09-26','18:00:00','19:00:00',1,'available',2,0,'2025-09-19 10:00:00');
/*!40000 ALTER TABLE `courses` ENABLE KEYS */;

--
-- Table structure for table `evaluations`
--

DROP TABLE IF EXISTS `evaluations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `evaluations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `booking_id` int NOT NULL,
  `evaluator_id` int NOT NULL,
  `evaluated_id` int NOT NULL,
  `rating` int NOT NULL,
  `content` text,
  `evaluation_type` varchar(20) NOT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `booking_id` (`booking_id`),
  KEY `evaluator_id` (`evaluator_id`),
  KEY `evaluated_id` (`evaluated_id`),
  CONSTRAINT `evaluations_ibfk_1` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`),
  CONSTRAINT `evaluations_ibfk_2` FOREIGN KEY (`evaluator_id`) REFERENCES `users` (`id`),
  CONSTRAINT `evaluations_ibfk_3` FOREIGN KEY (`evaluated_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=14 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `evaluations`
--

/*!40000 ALTER TABLE `evaluations` DISABLE KEYS */;
INSERT INTO `evaluations` VALUES (1,1,9,3,5,'王教练非常专业，教学方法很好，孩子进步很快！','student_to_coach','2025-09-20 20:00:00'),(2,2,11,3,5,'技术指导很到位，动作纠正及时，非常满意！','student_to_coach','2025-09-20 20:30:00'),(3,3,10,4,4,'李教练很耐心，适合初学者，讲解清楚。','student_to_coach','2025-09-20 21:00:00'),(4,4,15,5,5,'张教练的弧圈球技术太厉害了，学到了很多！','student_to_coach','2025-09-21 19:00:00'),(5,5,13,5,4,'战术讲解很详细，比赛思路更清晰了。','student_to_coach','2025-09-21 19:30:00'),(6,6,12,6,4,'刘教练很适合教小朋友，很有亲和力。','student_to_coach','2025-09-21 20:00:00'),(7,7,16,6,3,'教学还可以，但希望能更多一些技术细节。','student_to_coach','2025-09-21 20:30:00'),(8,8,13,7,4,'陈教练的训练强度适中，很适合我的水平。','student_to_coach','2025-09-22 18:00:00'),(9,1,3,9,4,'小明学习很认真，基本功扎实，继续保持！','coach_to_student','2025-09-20 21:00:00'),(10,2,3,11,5,'小刚天赋很好，理解能力强，进步神速！','coach_to_student','2025-09-20 21:30:00'),(11,3,4,10,3,'小红需要多练习基本功，加强手感训练。','coach_to_student','2025-09-20 22:00:00'),(12,4,5,15,5,'小军技术已经很不错了，可以参加比赛了！','coach_to_student','2025-09-21 20:00:00'),(13,5,5,13,4,'小伟的战术意识在提高，继续努力！','coach_to_student','2025-09-21 20:30:00');
/*!40000 ALTER TABLE `evaluations` ENABLE KEYS */;

--
-- Table structure for table `payments`
--

DROP TABLE IF EXISTS `payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `student_id` int NOT NULL,
  `booking_id` int DEFAULT NULL,
  `amount` decimal(10,2) NOT NULL,
  `payment_type` varchar(20) NOT NULL,
  `payment_method` varchar(20) DEFAULT NULL,
  `description` varchar(255) DEFAULT NULL,
  `status` varchar(20) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `student_id` (`student_id`),
  KEY `booking_id` (`booking_id`),
  CONSTRAINT `payments_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `student_profiles` (`id`),
  CONSTRAINT `payments_ibfk_2` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payments`
--

/*!40000 ALTER TABLE `payments` DISABLE KEYS */;
INSERT INTO `payments` VALUES (1,1,NULL,1000.00,'charge','online','账户充值','completed','2025-03-01 10:00:00'),(2,2,NULL,800.00,'charge','offline','现金充值','completed','2025-03-05 11:00:00'),(3,3,NULL,1500.00,'charge','online','账户充值','completed','2025-03-10 12:00:00'),(4,4,NULL,500.00,'charge','offline','现金充值','completed','2025-03-15 13:00:00'),(5,5,NULL,1200.00,'charge','online','账户充值','completed','2025-03-20 14:00:00'),(6,6,NULL,600.00,'charge','offline','现金充值','completed','2025-03-25 15:00:00'),(7,7,NULL,2000.00,'charge','online','账户充值','completed','2025-04-01 16:00:00'),(8,8,NULL,400.00,'charge','offline','现金充值','completed','2025-04-05 17:00:00'),(9,9,NULL,1100.00,'charge','online','账户充值','completed','2025-04-10 18:00:00'),(10,10,NULL,800.00,'charge','offline','现金充值','completed','2025-04-15 19:00:00'),(11,1,1,200.00,'course_fee','balance','预约课程：正手攻球基础训练','completed','2025-09-18 08:30:00'),(12,3,1,200.00,'course_fee','balance','预约课程：正手攻球基础训练','completed','2025-09-18 09:00:00'),(13,2,2,150.00,'course_fee','balance','预约课程：反手推挡练习','completed','2025-09-18 10:00:00'),(14,7,3,200.00,'course_fee','balance','预约课程：弧圈球技术','completed','2025-09-19 08:30:00'),(15,5,3,200.00,'course_fee','balance','预约课程：弧圈球技术','completed','2025-09-19 09:00:00'),(16,4,4,80.00,'course_fee','balance','预约课程：儿童启蒙课程','completed','2025-09-19 10:00:00'),(17,8,4,80.00,'course_fee','balance','预约课程：儿童启蒙课程','completed','2025-09-19 10:30:00'),(18,5,5,150.00,'course_fee','balance','预约课程：战术训练','completed','2025-09-20 08:30:00'),(19,1,6,200.00,'course_fee','balance','预约课程：高级技术训练','completed','2025-09-21 09:00:00'),(20,7,6,200.00,'course_fee','balance','预约课程：高级技术训练','completed','2025-09-21 09:30:00'),(21,3,7,150.00,'course_fee','balance','预约课程：基础步法训练','completed','2025-09-21 10:00:00'),(22,6,9,80.00,'course_fee','balance','预约课程：少儿兴趣班','completed','2025-09-21 14:00:00'),(23,9,13,150.00,'refund','balance','取消预约退款：战术训练','completed','2025-09-21 10:30:00'),(24,10,14,80.00,'refund','balance','取消预约退款：儿童启蒙课程','completed','2025-09-20 08:30:00'),(25,1,NULL,500.00,'charge','online','账户充值','completed','2025-09-20 15:00:00'),(26,3,NULL,300.00,'charge','offline','现金充值','completed','2025-09-22 10:00:00');
/*!40000 ALTER TABLE `payments` ENABLE KEYS */;

--
-- Table structure for table `student_coaches`
--

DROP TABLE IF EXISTS `student_coaches`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `student_coaches` (
  `id` int NOT NULL AUTO_INCREMENT,
  `student_id` int NOT NULL,
  `coach_id` int NOT NULL,
  `status` varchar(20) DEFAULT NULL,
  `applied_at` datetime DEFAULT NULL,
  `approved_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_student_coach` (`student_id`,`coach_id`),
  KEY `coach_id` (`coach_id`),
  CONSTRAINT `student_coaches_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `student_profiles` (`id`),
  CONSTRAINT `student_coaches_ibfk_2` FOREIGN KEY (`coach_id`) REFERENCES `coach_profiles` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=18 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `student_coaches`
--

/*!40000 ALTER TABLE `student_coaches` DISABLE KEYS */;
INSERT INTO `student_coaches` VALUES (1,1,1,'approved','2025-03-02 09:00:00','2025-03-02 10:00:00'),(2,1,2,'approved','2025-03-03 09:00:00','2025-03-03 11:00:00'),(3,2,4,'approved','2025-03-06 09:00:00','2025-03-06 10:00:00'),(4,3,1,'approved','2025-03-11 09:00:00','2025-03-11 10:00:00'),(5,3,3,'approved','2025-03-12 09:00:00','2025-03-12 11:00:00'),(6,4,4,'approved','2025-03-16 09:00:00','2025-03-16 10:00:00'),(7,5,2,'approved','2025-03-21 09:00:00','2025-03-21 10:00:00'),(8,5,5,'approved','2025-03-22 09:00:00','2025-03-22 11:00:00'),(9,6,4,'approved','2025-03-26 09:00:00','2025-03-26 10:00:00'),(10,7,1,'approved','2025-04-02 09:00:00','2025-04-02 10:00:00'),(11,7,3,'approved','2025-04-03 09:00:00','2025-04-03 11:00:00'),(12,8,4,'approved','2025-04-06 09:00:00','2025-04-06 10:00:00'),(13,9,2,'approved','2025-04-11 09:00:00','2025-04-11 10:00:00'),(14,9,5,'approved','2025-04-12 09:00:00','2025-04-12 11:00:00'),(15,10,4,'approved','2025-04-16 09:00:00','2025-04-16 10:00:00'),(16,2,2,'pending','2025-09-22 14:00:00',NULL),(17,6,5,'pending','2025-09-21 15:00:00',NULL);
/*!40000 ALTER TABLE `student_coaches` ENABLE KEYS */;

--
-- Table structure for table `student_profiles`
--

DROP TABLE IF EXISTS `student_profiles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `student_profiles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `level` varchar(20) DEFAULT NULL,
  `emergency_contact` varchar(50) DEFAULT NULL,
  `emergency_phone` varchar(20) DEFAULT NULL,
  `medical_info` text,
  `balance` decimal(10,2) DEFAULT NULL,
  `total_hours` int DEFAULT NULL,
  `coach_count` int DEFAULT NULL,
  `max_coaches` int DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `student_profiles_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `student_profiles`
--

/*!40000 ALTER TABLE `student_profiles` DISABLE KEYS */;
INSERT INTO `student_profiles` VALUES (1,9,'beginner','小明爸爸','13600136001','无特殊疾病',800.00,20,2,2,'2025-03-01 08:00:00'),(2,10,'beginner','小红妈妈','13600136002','轻微近视',600.00,15,1,2,'2025-03-05 09:00:00'),(3,11,'intermediate','小刚爸爸','13600136003','无',1200.00,35,2,2,'2025-03-10 10:00:00'),(4,12,'beginner','小丽妈妈','13600136004','无',400.00,8,1,2,'2025-03-15 11:00:00'),(5,13,'intermediate','小伟爸爸','13600136005','无',1000.00,28,2,2,'2025-03-20 12:00:00'),(6,14,'beginner','小芳妈妈','13600136006','无',500.00,12,1,2,'2025-03-25 13:00:00'),(7,15,'advanced','小军爸爸','13600136007','无',1500.00,50,2,2,'2025-04-01 14:00:00'),(8,16,'beginner','小雨妈妈','13600136008','哮喘',300.00,6,1,2,'2025-04-05 15:00:00'),(9,17,'intermediate','小雷爸爸','13600136009','无',900.00,25,2,2,'2025-04-10 16:00:00'),(10,18,'beginner','小雪妈妈','13600136010','无',700.00,18,1,2,'2025-04-15 17:00:00');
/*!40000 ALTER TABLE `student_profiles` ENABLE KEYS */;

--
-- Table structure for table `system_logs`
--

DROP TABLE IF EXISTS `system_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `system_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `action` varchar(100) NOT NULL,
  `description` text,
  `ip_address` varchar(45) DEFAULT NULL,
  `user_agent` varchar(255) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `system_logs_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `system_logs`
--

/*!40000 ALTER TABLE `system_logs` DISABLE KEYS */;
INSERT INTO `system_logs` VALUES (1,1,'用户登录','用户 admin 登录系统','192.168.1.100','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-09-23 08:00:00'),(2,3,'用户登录','用户 coach_wang 登录系统','192.168.1.101','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-09-23 08:30:00'),(3,9,'用户登录','用户 student_xiaoming 登录系统','192.168.1.102','Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)','2025-09-23 09:00:00'),(4,NULL,'用户注册','新用户 coach_pending 注册，角色：coach','192.168.1.103','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-09-20 15:00:00'),(5,NULL,'用户注册','新用户 student_xiaoxue 注册，角色：student','192.168.1.104','Mozilla/5.0 (Android 10; Mobile)','2025-04-15 17:00:00'),(6,1,'审核用户','审核通过用户：coach_wang','192.168.1.100','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-02-01 11:00:00'),(7,1,'添加校区','添加校区：海淀分校','192.168.1.100','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-02-01 12:00:00'),(8,1,'添加支付记录','为学员 小明 添加charge记录：500.0元','192.168.1.100','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-09-20 15:30:00'),(9,3,'审核学员申请','教练审核通过学员申请：小明','192.168.1.101','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-03-02 10:00:00'),(10,3,'安排课程','教练安排课程：正手攻球基础训练','192.168.1.101','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-09-15 08:00:00'),(11,4,'审核学员申请','教练审核通过学员申请：小红','192.168.1.105','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-03-06 10:00:00'),(12,5,'完成课程','教练标记课程完成：弧圈球技术','192.168.1.106','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-09-21 15:30:00'),(13,9,'选择教练','学员申请选择教练：王教练','192.168.1.102','Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)','2025-03-02 09:00:00'),(14,9,'预约课程','学员预约课程：正手攻球基础训练','192.168.1.102','Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)','2025-09-18 08:30:00'),(15,11,'账户充值','学员充值：300.0元','192.168.1.107','Mozilla/5.0 (Android 10; Mobile)','2025-09-22 10:00:00'),(16,13,'提交评价','学员评价教练：陈教练，评分：4分','192.168.1.108','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-09-22 18:00:00'),(17,1,'用户登录','用户 admin 登录系统','192.168.1.100','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-09-23 07:30:00'),(18,2,'用户登录','用户 manager1 登录系统','192.168.1.109','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-09-23 08:15:00'),(19,4,'更新个人信息','教练更新个人信息','192.168.1.105','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36','2025-09-22 16:00:00'),(20,10,'预约课程','学员预约课程：少儿兴趣班','192.168.1.110','Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X)','2025-09-21 14:00:00'),(21,3,'用户退出','用户 222222 退出系统','127.0.0.1','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36 Edg/140.0.0.0','2025-09-23 22:33:21'),(22,1,'用户登录','用户 admin 登录系统','127.0.0.1','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36 Edg/140.0.0.0','2025-09-23 22:33:25');
/*!40000 ALTER TABLE `system_logs` ENABLE KEYS */;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(80) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` varchar(20) NOT NULL,
  `real_name` varchar(50) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `email` varchar(120) DEFAULT NULL,
  `gender` varchar(10) DEFAULT NULL,
  `age` int DEFAULT NULL,
  `status` varchar(20) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'admin','123456','admin','系统管理员','13800138000','admin@pingpong.com','男',35,'active','2025-01-01 00:00:00','2025-09-23 08:00:00'),(2,'manager1','Manager123!','admin','张经理','13800138001','manager1@pingpong.com','女',32,'active','2025-01-10 09:00:00','2025-09-20 10:00:00'),(3,'coach_wang','Coach123!','coach','王教练','13900139001','wang@pingpong.com','男',28,'active','2025-02-01 10:00:00','2025-09-22 14:00:00'),(4,'coach_li','Coach456!','coach','李教练','13900139002','li@pingpong.com','女',26,'active','2025-02-05 11:00:00','2025-09-21 15:00:00'),(5,'coach_zhang','Coach789!','coach','张教练','13900139003','zhang@pingpong.com','男',30,'active','2025-02-10 12:00:00','2025-09-20 16:00:00'),(6,'coach_liu','Coach101!','coach','刘教练','13900139004','liu@pingpong.com','女',24,'active','2025-02-15 13:00:00','2025-09-19 17:00:00'),(7,'coach_chen','Coach202!','coach','陈教练','13900139005','chen@pingpong.com','男',32,'active','2025-02-20 14:00:00','2025-09-18 18:00:00'),(8,'coach_pending','Coach303!','coach','待审核教练','13900139006','pending@pingpong.com','女',25,'pending','2025-09-20 15:00:00','2025-09-20 15:00:00'),(9,'student_xiaoming','Student123!','student','小明','13700137001','xiaoming@student.com','男',12,'active','2025-03-01 08:00:00','2025-09-22 09:00:00'),(10,'student_xiaohong','Student456!','student','小红','13700137002','xiaohong@student.com','女',11,'active','2025-03-05 09:00:00','2025-09-21 10:00:00'),(11,'student_xiaogang','Student789!','student','小刚','13700137003','xiaogang@student.com','男',13,'active','2025-03-10 10:00:00','2025-09-20 11:00:00'),(12,'student_xiaoli','Student101!','student','小丽','13700137004','xiaoli@student.com','女',10,'active','2025-03-15 11:00:00','2025-09-19 12:00:00'),(13,'student_xiaowei','Student202!','student','小伟','13700137005','xiaowei@student.com','男',14,'active','2025-03-20 12:00:00','2025-09-18 13:00:00'),(14,'student_xiaofang','Student303!','student','小芳','13700137006','xiaofang@student.com','女',12,'active','2025-03-25 13:00:00','2025-09-17 14:00:00'),(15,'student_xiaojun','Student404!','student','小军','13700137007','xiaojun@student.com','男',15,'active','2025-04-01 14:00:00','2025-09-16 15:00:00'),(16,'student_xiaoyu','Student505!','student','小雨','13700137008','xiaoyu@student.com','女',11,'active','2025-04-05 15:00:00','2025-09-15 16:00:00'),(17,'student_xiaolei','Student606!','student','小雷','13700137009','xiaolei@student.com','男',13,'active','2025-04-10 16:00:00','2025-09-14 17:00:00'),(18,'student_xiaoxue','Student707!','student','小雪','13700137010','xiaoxue@student.com','女',12,'active','2025-04-15 17:00:00','2025-09-13 18:00:00');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;

--
-- Dumping routines for database 'pingpang'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-09-24  6:34:35
