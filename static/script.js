document.addEventListener('DOMContentLoaded', () => {
  // Elements
  const form = document.getElementById('valuation-form');
  const predictBtn = document.getElementById('predict-btn');
  const btnText = predictBtn.querySelector('.btn-text');
  const btnLoader = predictBtn.querySelector('.btn-loader');
  
  const ageSlider = document.getElementById('age');
  const ageBadge = document.getElementById('age-badge');
  const areaInput = document.getElementById('area_sqft');
  const sqmDisplay = document.getElementById('sqm-display');

  const idleState = document.getElementById('idle-state');
  const activeState = document.getElementById('active-state');

  const resPrice = document.getElementById('res-price');
  const resRange = document.getElementById('res-range');
  const resState = document.getElementById('res-state');
  const resConfig = document.getElementById('res-config');
  const resRate = document.getElementById('res-rate');
  const resZoneBadge = document.getElementById('res-zone-badge');

  const resDownpayment = document.getElementById('res-downpayment');
  const resLoan = document.getElementById('res-loan');
  const resEmi = document.getElementById('res-emi');

  // Slider & Area Real-Time Converters
  ageSlider.addEventListener('input', (e) => {
    const val = e.target.value;
    ageBadge.textContent = val === '0' ? 'Brand New (0 Yrs)' : `${val} Years Old`;
  });

  areaInput.addEventListener('input', (e) => {
    const sqft = parseFloat(e.target.value) || 0;
    const sqm = (sqft * 0.092903).toFixed(2);
    sqmDisplay.textContent = `≈ ${sqm} Sq. Meters`;
  });

  // Setup Pill Selector Listeners
  setupPillGroup('bhk-pills', 'bhk');
  setupPillGroup('bath-pills', 'bathrooms');

  function setupPillGroup(containerId, hiddenInputId) {
    const container = document.getElementById(containerId);
    const hiddenInput = document.getElementById(hiddenInputId);
    const buttons = container.querySelectorAll('.pill-btn');

    buttons.forEach(btn => {
      btn.addEventListener('click', () => {
        buttons.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        hiddenInput.value = btn.getAttribute('data-value');
      });
    });
  }

  // Quick Area Setter Helper
  window.setArea = function(sqft) {
    areaInput.value = sqft;
    const sqm = (sqft * 0.092903).toFixed(2);
    sqmDisplay.textContent = `≈ ${sqm} Sq. Meters`;
  };

  // Indian Number Format Helper (JS side)
  function formatINR(val) {
    if (val >= 10000000) {
      return `₹ ${(val / 10000000).toFixed(2)} Cr`;
    } else if (val >= 100000) {
      return `₹ ${(val / 100000).toFixed(2)} Lakh`;
    } else {
      return `₹ ${Math.round(val).toLocaleString('en-IN')}`;
    }
  }

  // Calculate Loan EMI (@ 8.5% for 20 years)
  function calculateEMI(principal) {
    const rate = 8.5 / 12 / 100;
    const n = 20 * 12;
    const emi = (principal * rate * Math.pow(1 + rate, n)) / (Math.pow(1 + rate, n) - 1);
    return Math.round(emi);
  }

  // Form Submit Execution
  form.addEventListener('submit', async (e) => {
    e.preventDefault();

    const payload = {
      state: document.getElementById('state').value,
      zone: document.querySelector('input[name="zone"]:checked').value,
      area_sqft: areaInput.value,
      bhk: document.getElementById('bhk').value,
      bathrooms: document.getElementById('bathrooms').value,
      age: ageSlider.value
    };

    // UI Loading State
    predictBtn.disabled = true;
    btnText.classList.add('hidden');
    btnLoader.classList.remove('hidden');

    try {
      const response = await fetch('/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const data = await response.json();

      if (data.success) {
        // Toggle view
        idleState.classList.add('hidden');
        activeState.classList.remove('hidden');

        // Populate Main Results
        resPrice.textContent = data.formatted_price;
        resRange.textContent = `Projected Range: ${data.range_lower} – ${data.range_upper}`;
        resState.textContent = data.state;
        resConfig.textContent = `${data.bhk} BHK • ${data.bathrooms} Bath`;
        resRate.textContent = data.rate_per_sqft;
        resZoneBadge.textContent = `${data.zone} Zone`;

        // Calculate Financial Details
        const rawArea = parseFloat(payload.area_sqft);
        const ratePerSqFtNum = parseFloat(data.rate_per_sqft.replace(/[^0-9.]/g, ''));
        const totalEstimatedPrice = ratePerSqFtNum * rawArea;

        const downPayment = totalEstimatedPrice * 0.20;
        const loanAmount = totalEstimatedPrice * 0.80;
        const monthlyEmi = calculateEMI(loanAmount);

        resDownpayment.textContent = formatINR(downPayment);
        resLoan.textContent = formatINR(loanAmount);
        resEmi.textContent = `₹ ${monthlyEmi.toLocaleString('en-IN')} / mo`;
      } else {
        alert('Prediction error: ' + data.error);
      }
    } catch (err) {
      alert('Unable to reach server. Please ensure python app.py is running.');
    } finally {
      predictBtn.disabled = false;
      btnText.classList.remove('hidden');
      btnLoader.classList.add('hidden');
    }
  });
});