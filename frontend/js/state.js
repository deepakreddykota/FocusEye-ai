// DOM REFERENCES
let loginPage;
let createPage;
let dashboard;
let video;
let canvas;
let studentsGrid;

// GLOBAL APPLICATION STATE
let stream            = null;
let detectionInterval = null;
let fixedStudentCount = 5;
let cameraActive      = true;
let modelsLoaded      = false;

// Student registry database
let registryList = [
  { seat: 1, name: "Alice Jenkins" },
  { seat: 2, name: "Bob Harrison" },
  { seat: 3, name: "Charlie Smith" },
  { seat: 4, name: "David Miller" },
  { seat: 5, name: "Eva Carter" }
];

const emotions = ["Happy", "Focused", "Neutral", "Sleepy", "Confused"];

// Threshold alarm setting
let alertThreshold = 65;

// Teacher observations
let teacherNotes = [];

// Session Scheduler variables
let schedulerTimer = null;
let schedulerSecondsLeft = 0;

// Camera selection state ("front" or "back")
let currentCameraMode = "front";

