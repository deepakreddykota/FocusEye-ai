// TEACHER NOTES
function addTeacherNote() {
  const noteInput = document.getElementById("teacherNoteInput");
  const text = noteInput.value.trim();
  if (!text) return;
  teacherNotes.unshift({
    time: new Date().toLocaleTimeString(),
    text: text
  });
  noteInput.value = "";
  renderNotes();
}

function renderNotes() {
  const list = document.getElementById("teacherNotesList");
  if (!list) return;
  list.innerHTML = "";
  teacherNotes.forEach(note => {
    list.innerHTML += `
      <li>
        <span class="note-time">${note.time}</span>
        <p>${note.text}</p>
      </li>
    `;
  });
}
