// 오늘 날짜를 기본값으로 설정
const dateInput = document.getElementById("date");
const today = new Date().toISOString().split("T")[0];
dateInput.value = today;

const form = document.getElementById("meal-form");
const resultDiv = document.getElementById("result");
const searchBtn = document.getElementById("search-btn");

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const location = document.getElementById("location").value.trim();
  const schoolName = document.getElementById("school-name").value.trim();
  const date = dateInput.value;

  if (!location || !schoolName || !date) return;

  // 로딩 상태
  searchBtn.disabled = true;
  searchBtn.textContent = "조회 중...";
  resultDiv.className = "result";
  resultDiv.innerHTML = '<p class="loading">급식 정보를 불러오는 중...</p>';

  try {
    const params = new URLSearchParams({ location, school_name: schoolName, date });
    const response = await fetch(`/api/meal?${params}`);
    const data = await response.json();

    if (!response.ok) {
      showError(data.error || "알 수 없는 오류가 발생했습니다.");
      return;
    }

    showMenu(data);
  } catch (err) {
    showError("서버에 연결할 수 없습니다. 잠시 후 다시 시도해주세요.");
  } finally {
    searchBtn.disabled = false;
    searchBtn.textContent = "조회하기";
  }
});

function showMenu(data) {
  const dateStr = `${data.date.slice(0, 4)}년 ${data.date.slice(4, 6)}월 ${data.date.slice(6, 8)}일`;
  const items = data.menu
    .map((item) => `<li>${item}</li>`)
    .join("");

  resultDiv.className = "result success";
  resultDiv.innerHTML = `
    <div class="result-title">${data.school} · ${dateStr} 급식</div>
    <ul class="menu-list">${items}</ul>
  `;
}

function showError(message) {
  resultDiv.className = "result error";
  resultDiv.innerHTML = `<p>${message}</p>`;
}
