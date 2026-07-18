/**
 * Daily route entry calculations
 * net = previous + requested + received - returned
 * amount = net * price
 * Sum sales/returns into header fields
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

  function calcItemRow(row) {
    var previous = row.querySelector('[data-role="previous"]');
    var requested = row.querySelector('[data-role="requested"]');
    var received = row.querySelector('[data-role="received"]');
    var returned = row.querySelector('[data-role="returned"]');
    var net = row.querySelector('[data-role="net"]');
    var price = row.querySelector('[data-role="price"]');
    var amount = row.querySelector('[data-role="amount"]');
    var netVal = num(previous) + num(requested) + num(received) - num(returned);
    setNum(net, netVal);
    setNum(amount, netVal * num(price));
  }

  function sumItems() {
    var sales = 0;
    var returns = 0;
    document.querySelectorAll('#items-table tbody tr').forEach(function (row) {
      if (row.querySelector('[id$="-DELETE"]:checked')) return;
      sales += num(row.querySelector('[data-role="amount"]'));
      returns += num(row.querySelector('[data-role="returned"]')) *
        num(row.querySelector('[data-role="price"]'));
    });
    return { sales: sales, returns: returns };
  }

  function sumClients() {
    var sales = 0;
    var returns = 0;
    document.querySelectorAll('#clients-table tbody tr').forEach(function (row) {
      if (row.querySelector('[id$="-DELETE"]:checked')) return;
      var typeEl = row.querySelector('[data-role="tx-type"]');
      var value = num(row.querySelector('[data-role="value"]'));
      var type = typeEl ? typeEl.value : 'sale';
      if (type === 'return') returns += value;
      else sales += value;
    });
    return { sales: sales, returns: returns };
  }

  function updateHeaders() {
    var items = sumItems();
    var clients = sumClients();
    // Prefer client totals when any client rows have values; else item totals
    var sales = clients.sales || items.sales;
    var returns = clients.returns || items.returns;
    // If both exist, combine
    if (clients.sales && items.sales) sales = clients.sales;
    if (clients.returns && items.returns) returns = clients.returns;
    if (clients.sales || clients.returns) {
      sales = clients.sales;
      returns = clients.returns;
    } else {
      sales = items.sales;
      returns = items.returns;
    }

    setNum(document.querySelector('[data-total="sales"]'), sales);
    setNum(document.querySelector('[data-total="returns"]'), returns);
    var cash = num(document.querySelector('[data-cash="collected"]'));
    setNum(document.querySelector('[data-total="remaining"]'), sales - returns - cash);

    var fs = document.getElementById('footer-item-sales');
    var fr = document.getElementById('footer-item-returns');
    if (fs) fs.textContent = items.sales.toLocaleString('ar-EG');
    if (fr) fr.textContent = items.returns.toLocaleString('ar-EG');
  }

  function onInput(e) {
    var row = e.target.closest('tr');
    if (row && row.closest('#items-table')) calcItemRow(row);
    updateHeaders();
  }

  function fillPrice(select) {
    var row = select.closest('tr');
    if (!row || !window.SD_PRODUCTS) return;
    var price = row.querySelector('[data-role="price"]');
    var id = parseInt(select.value, 10);
    var p = window.SD_PRODUCTS.find(function (x) { return x.id === id; });
    if (p && price) {
      price.value = p.price;
      calcItemRow(row);
      updateHeaders();
    }
  }

  function addFormsetRow(prefix, tableBodyId) {
    var total = document.getElementById('id_' + prefix + '-TOTAL_FORMS');
    var empty = document.getElementById(prefix + '-empty-row');
    var body = document.getElementById(tableBodyId);
    if (!total || !empty || !body) return;
    var index = parseInt(total.value, 10);
    var tr = document.createElement('tr');
    tr.className = 'formset-row';
    tr.innerHTML = empty.innerHTML.replace(/__prefix__/g, index);
    body.appendChild(tr);
    total.value = index + 1;
  }

  document.addEventListener('DOMContentLoaded', function () {
    var form = document.getElementById('sd-entry-form');
    if (!form) return;
    form.addEventListener('input', onInput);
    form.addEventListener('change', function (e) {
      if (e.target.classList.contains('product-select')) fillPrice(e.target);
      onInput(e);
    });
    document.querySelectorAll('[data-add-formset]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var prefix = btn.getAttribute('data-add-formset');
        addFormsetRow(prefix, prefix === 'items' ? 'items-tbody' : 'clients-tbody');
      });
    });
    document.querySelectorAll('#items-table tbody tr').forEach(calcItemRow);
    updateHeaders();
  });
})();
