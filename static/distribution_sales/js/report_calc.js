/**
 * حسابات فورية لنموذج التقرير اليومي
 * net = qty - returned - credit
 * total = qty * price
 * remaining_today = required - received
 * total_remaining = previous + remaining_today
 */
(function () {
  'use strict';

  function num(el) {
    if (!el) return 0;
    var v = parseFloat(String(el.value).replace(/,/g, ''));
    return isNaN(v) ? 0 : v;
  }

  function setNum(el, value) {
    if (!el) return;
    el.value = (Math.round(value * 100) / 100).toFixed(2);
  }

  function rowOf(el) {
    return el.closest('tr');
  }

  function calcWithdrawalRow(row) {
    if (!row) return;
    var qty = row.querySelector('[data-role="qty"]');
    var returned = row.querySelector('[data-role="returned"]');
    var credit = row.querySelector('[data-role="credit-qty"]');
    var net = row.querySelector('[data-role="net"]');
    setNum(net, num(qty) - num(returned) - num(credit));
  }

  function calcMoneyRow(row) {
    if (!row) return;
    var qty = row.querySelector('[data-role="qty"]');
    var price = row.querySelector('[data-role="price"]');
    var total = row.querySelector('[data-role="total"]');
    setNum(total, num(qty) * num(price));
  }

  function sumTable(tableSelector, role) {
    var total = 0;
    document.querySelectorAll(tableSelector + ' tbody tr').forEach(function (row) {
      if (row.querySelector('[id$="-DELETE"]:checked')) return;
      var el = row.querySelector('[data-role="' + role + '"]');
      total += num(el);
    });
    return total;
  }

  function updateSaleReturnFooters() {
    var sales = sumTable('#sale-table', 'total');
    var returns = sumTable('#return-table', 'total');
    var salesEl = document.getElementById('footer-sales-total');
    var returnsEl = document.getElementById('footer-returns-total');
    if (salesEl) salesEl.textContent = sales.toLocaleString('ar-EG');
    if (returnsEl) returnsEl.textContent = returns.toLocaleString('ar-EG');

    var salesInput = document.querySelector('[data-cash="total-sales"]');
    var returnsInput = document.querySelector('[data-cash="total-returns"]');
    setNum(salesInput, sales);
    setNum(returnsInput, returns);
  }

  function updateCash() {
    var previous = document.querySelector('[data-cash="previous"]');
    var required = document.querySelector('[data-cash="required"]');
    var received = document.querySelector('[data-cash="received"]');
    var remainingToday = document.querySelector('[data-cash="remaining-today"]');
    var totalRemaining = document.querySelector('[data-cash="total-remaining"]');
    var rem = num(required) - num(received);
    setNum(remainingToday, rem);
    setNum(totalRemaining, num(previous) + rem);
  }

  function onInput(e) {
    var t = e.target;
    if (!t.classList.contains('calc-input') && t.getAttribute('data-cash') === null) {
      return;
    }
    var row = rowOf(t);
    if (row && row.closest('#withdrawal-table')) calcWithdrawalRow(row);
    if (row && (row.closest('#sale-table') || row.closest('#return-table'))) {
      calcMoneyRow(row);
      updateSaleReturnFooters();
    }
    if (t.getAttribute('data-cash') !== null || t.classList.contains('calc-input')) {
      updateCash();
      updateSaleReturnFooters();
    }
  }

  function fillPriceFromProduct(select) {
    var row = rowOf(select);
    if (!row) return;
    var priceInput = row.querySelector('[data-role="price"]');
    if (!priceInput || !window.REPORT_PRODUCTS) return;
    var id = parseInt(select.value, 10);
    var product = window.REPORT_PRODUCTS.find(function (p) { return p.id === id; });
    if (product) {
      priceInput.value = product.price;
      calcMoneyRow(row);
      updateSaleReturnFooters();
    }
  }

  function filterCreditClients() {
    var lineSelect = document.getElementById('id_line');
    if (!lineSelect || !window.CLIENTS_BY_LINE) return;
    var lineId = lineSelect.value;
    var clients = window.CLIENTS_BY_LINE[lineId] || [];
    document.querySelectorAll('.client-select').forEach(function (sel) {
      var current = sel.value;
      var options = '<option value="">---------</option>';
      clients.forEach(function (c) {
        options += '<option value="' + c.id + '"' +
          (String(c.id) === String(current) ? ' selected' : '') +
          '>' + c.name + '</option>';
      });
      sel.innerHTML = options;
    });
    var distLabel = document.getElementById('distributor-label');
    if (distLabel && lineSelect.selectedOptions[0]) {
      // اسم الموزع يُعرض من نص الخيار إن وُجد، أو عبر API
      fetch('/api/lines/' + lineId + '/')
        .then(function (r) { return r.json(); })
        .then(function (data) {
          distLabel.textContent = data.distributor || '—';
        })
        .catch(function () {
          distLabel.textContent = '—';
        });
    }
  }

  function cloneEmptyForm(prefix, tableBody) {
    var totalInput = document.getElementById('id_' + prefix + '-TOTAL_FORMS');
    if (!totalInput || !tableBody) return;
    var index = parseInt(totalInput.value, 10);
    var empty = document.getElementById(prefix + '-empty-row');
    if (!empty) return;
    var html = empty.innerHTML.replace(/__prefix__/g, index);
    var tr = document.createElement('tr');
    tr.className = 'formset-row';
    tr.innerHTML = html;
    tableBody.appendChild(tr);
    totalInput.value = index + 1;
    filterCreditClients();
  }

  document.addEventListener('DOMContentLoaded', function () {
    var form = document.getElementById('report-form');
    if (!form) return;

    form.addEventListener('input', onInput);
    form.addEventListener('change', function (e) {
      if (e.target.classList.contains('product-select')) {
        fillPriceFromProduct(e.target);
      }
      if (e.target.id === 'id_line') {
        filterCreditClients();
      }
      onInput(e);
    });

    document.querySelectorAll('[data-add-formset]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var prefix = btn.getAttribute('data-add-formset');
        var body = document.querySelector('#' + prefix + '-table tbody');
        cloneEmptyForm(prefix, body);
      });
    });

    filterCreditClients();
    updateCash();
    updateSaleReturnFooters();

    document.querySelectorAll('#withdrawal-table tbody tr').forEach(calcWithdrawalRow);
    document.querySelectorAll('#sale-table tbody tr, #return-table tbody tr').forEach(calcMoneyRow);
  });
})();
