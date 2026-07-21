// SEAT OCCUPANCY MAP
function renderOccupancyMap(studentCount) {
  const grid = document.getElementById("seatMapGrid");
  if (!grid) return;
  grid.innerHTML = "";
  const totalSeats = 20; // 5x4 Grid layout
  for (let i = 1; i <= totalSeats; i++) {
    const seat = document.createElement("div");
    if (i <= studentCount) {
      seat.className = "seat occupied";
      seat.innerText = `Seat ${i}\n(S${i})`;
    } else {
      seat.className = "seat empty";
      seat.innerText = `Seat ${i}\nEmpty`;
    }
    grid.appendChild(seat);
  }
}

// STUDENT REGISTRY RENDER
function renderRegistry() {
  const tableBody = document.getElementById("registryTableBody");
  if (!tableBody) return;
  tableBody.innerHTML = "";
  registryList.sort((a, b) => a.seat - b.seat);
  registryList.forEach(student => {
    tableBody.innerHTML += `
      <tr>
        <td>Desk ${student.seat}</td>
        <td>${student.name}</td>
        <td><button class="remove-btn" onclick="removeStudent(${student.seat})">Remove</button></td>
      </tr>
    `;
  });

  const manualCountEl = document.getElementById("manualCount");
  if (manualCountEl) {
    manualCountEl.innerText = registryList.length;
  }
}

function registerStudent() {
  const name = document.getElementById("regStudentName").value.trim();
  const seat = parseInt(document.getElementById("regStudentSeat").value);
  if (!name || isNaN(seat) || seat < 1) {
    alert("Please enter a valid student name and desk position.");
    return;
  }
  if (registryList.some(s => s.seat === seat)) {
    alert("This seat position is already occupied.");
    return;
  }
  registryList.push({ seat, name });
  document.getElementById("regStudentName").value = "";
  document.getElementById("regStudentSeat").value = "";
  renderRegistry();
}

function removeStudent(seat) {
  registryList = registryList.filter(s => s.seat !== seat);
  renderRegistry();
}
