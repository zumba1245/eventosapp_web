const TICKET_TYPES = ['VIP', 'Estudiante', 'General'];
const moneyFormatter = new Intl.NumberFormat('es-PE', {
  style: 'currency',
  currency: 'PEN',
  minimumFractionDigits: 2,
});

export function initCreateEventForm({ createEvent, redirectTo = '/' }) {
  return initEventForm({
    mode: 'create',
    redirectTo,
    saveEvent: ({ data }) => createEvent(data),
  });
}

export function initEditEventForm({
  loadEvent,
  updateEvent,
  redirectTo = '/',
}) {
  return initEventForm({
    mode: 'edit',
    redirectTo,
    loadEvent,
    saveEvent: ({ eventId, data }) => updateEvent(eventId, data),
  });
}

function initEventForm({ mode, loadEvent, saveEvent, redirectTo }) {
  const form = document.getElementById('form-evento');
  if (!form) return;

  const msg = document.getElementById('mensaje');
  const loadState = document.getElementById('estado-carga');
  const submitBtn = document.getElementById('btn-submit');
  const ticketsList = document.getElementById('tickets-list');
  const ticketTemplate = document.getElementById('ticket-template');
  const participantesList = document.getElementById('participantes-list');
  const participanteTemplate = document.getElementById('participante-template');
  const compraTemplate = document.getElementById('compra-template');
  const addTicketBtn = document.getElementById('btn-add-ticket');
  const addParticipanteBtn = document.getElementById('btn-add-participante');

  const state = {
    eventId: '',
  };

  const showMessage = (variant, text) => {
    const styles = {
      error:
        'p-3 rounded-lg text-sm bg-red-50 text-red-700 ring-1 ring-red-600/10',
      success:
        'p-3 rounded-lg text-sm bg-green-50 text-green-700 ring-1 ring-green-600/10',
    };
    msg.className = styles[variant] || styles.error;
    msg.textContent = text;
  };

  const clearMessage = () => {
    msg.className = 'hidden';
    msg.textContent = '';
  };

  const ensureOption = (select, value, label = value) => {
    if (!value) return;
    const hasOption = Array.from(select.options).some(
      (option) => option.value === value,
    );
    if (hasOption) return;

    const option = document.createElement('option');
    option.value = value;
    option.textContent = label;
    select.appendChild(option);
  };

  const setTicketSelectValue = (select, value = '') => {
    ensureOption(select, value, `${value} (existente)`);
    select.value = value;
  };

  const getAvailableTicketTypes = () =>
    Array.from(ticketsList.querySelectorAll('.ticket-row .ticket-tipo'))
      .map((select) => select.value.trim())
      .filter(Boolean);

  const readTickets = () =>
    Array.from(ticketsList.querySelectorAll('.ticket-row')).map((row) => ({
      tipo: row.querySelector('.ticket-tipo').value.trim(),
      precio: parseFloat(row.querySelector('.ticket-precio').value),
      cantidad: parseInt(row.querySelector('.ticket-cantidad').value, 10),
    }));

  const readParticipantes = () =>
    Array.from(participantesList.querySelectorAll('.participante-card')).map(
      (card) => ({
        nombre: card.querySelector('.participante-nombre').value.trim(),
        ticket_compras: Array.from(card.querySelectorAll('.compra-row')).map(
          (row) => ({
            ticket_tipo: row.querySelector('.compra-ticket-tipo').value.trim(),
            precio_unitario: parseFloat(
              row.querySelector('.compra-precio-unitario').value,
            ),
            cantidad: parseInt(
              row.querySelector('.compra-cantidad').value,
              10,
            ),
          }),
        ),
      }),
    );

  const sumTicketQuantity = (tickets) =>
    tickets.reduce((total, ticket) => total + ticket.cantidad, 0);

  const formatMoney = (value) => moneyFormatter.format(Number(value || 0));

  const findTicketPrice = (ticketType) => {
    const ticket = readTickets().find((item) => item.tipo === ticketType);
    return ticket ? ticket.precio : null;
  };

  const syncTicketRemoveButtons = () => {
    const rows = Array.from(ticketsList.querySelectorAll('.ticket-row'));
    const disableRemove = rows.length === 1;

    rows.forEach((row) => {
      row.querySelector('.btn-remove-ticket').disabled = disableRemove;
    });
  };

  const syncCompraRemoveButtons = (participanteCard) => {
    const rows = Array.from(participanteCard.querySelectorAll('.compra-row'));
    const disableRemove = rows.length === 1;

    rows.forEach((row) => {
      row.querySelector('.btn-remove-compra').disabled = disableRemove;
    });
  };

  const syncCompraTypeOptions = () => {
    const availableTypes = getAvailableTicketTypes();

    participantesList
      .querySelectorAll('.compra-ticket-tipo')
      .forEach((select) => {
        const currentValue = select.value;
        const placeholder = '<option value="">Selecciona un ticket del evento</option>';
        const dynamicOptions = availableTypes
          .map((value) => `<option value="${value}">${value}</option>`)
          .join('');

        select.innerHTML = `${placeholder}${dynamicOptions}`;
        ensureOption(select, currentValue, `${currentValue} (existente)`);
        select.value = currentValue;
      });
  };

  const updateParticipanteTotal = (participanteCard) => {
    const total = Array.from(participanteCard.querySelectorAll('.compra-row'))
      .reduce((sum, row) => {
        const precio = parseFloat(
          row.querySelector('.compra-precio-unitario').value || '0',
        );
        const cantidad = parseInt(
          row.querySelector('.compra-cantidad').value || '0',
          10,
        );
        return sum + precio * cantidad;
      }, 0);

    participanteCard.querySelector('.participante-total').textContent =
      formatMoney(total);
  };

  const appendTicketRow = (ticket = {}) => {
    const fragment = ticketTemplate.content.cloneNode(true);
    const row = fragment.querySelector('.ticket-row');
    const ticketTypeSelect = row.querySelector('.ticket-tipo');

    setTicketSelectValue(ticketTypeSelect, String(ticket.tipo || ''));
    row.querySelector('.ticket-precio').value =
      ticket.precio !== undefined ? String(ticket.precio) : '';
    row.querySelector('.ticket-cantidad').value =
      ticket.cantidad !== undefined ? String(ticket.cantidad) : '';

    ticketsList.appendChild(fragment);
    syncTicketRemoveButtons();
    syncCompraTypeOptions();
  };

  const appendCompraRow = (comprasList, compra = {}) => {
    const fragment = compraTemplate.content.cloneNode(true);
    const row = fragment.querySelector('.compra-row');
    const compraTypeSelect = row.querySelector('.compra-ticket-tipo');

    row.querySelector('.compra-precio-unitario').value =
      compra.precio_unitario !== undefined ? String(compra.precio_unitario) : '';
    row.querySelector('.compra-cantidad').value =
      compra.cantidad !== undefined ? String(compra.cantidad) : '';

    comprasList.appendChild(fragment);
    syncCompraTypeOptions();

    if (compra.ticket_tipo) {
      ensureOption(
        compraTypeSelect,
        compra.ticket_tipo,
        `${compra.ticket_tipo} (existente)`,
      );
      compraTypeSelect.value = compra.ticket_tipo;
    }
  };

  const appendParticipanteCard = (participante = {}) => {
    const fragment = participanteTemplate.content.cloneNode(true);
    participantesList.appendChild(fragment);

    const card = participantesList.lastElementChild;
    const comprasList = card.querySelector('.compras-list');
    card.querySelector('.participante-nombre').value = String(
      participante.nombre || '',
    );

    const compras = participante.ticket_compras || [];
    if (compras.length) {
      compras.forEach((compra) => appendCompraRow(comprasList, compra));
    } else {
      appendCompraRow(comprasList);
    }

    syncCompraRemoveButtons(card);
    updateParticipanteTotal(card);
  };

  const renderTickets = (tickets = []) => {
    ticketsList.innerHTML = '';
    if (tickets.length) {
      tickets.forEach((ticket) => appendTicketRow(ticket));
    } else {
      appendTicketRow();
    }
    syncTicketRemoveButtons();
  };

  const renderParticipantes = (participantes = []) => {
    participantesList.innerHTML = '';
    participantes.forEach((participante) => appendParticipanteCard(participante));
    syncCompraTypeOptions();
  };

  const findDuplicate = (values) => {
    const seen = new Set();
    for (const value of values) {
      const normalized = value.trim().toLowerCase();
      if (seen.has(normalized)) return value;
      seen.add(normalized);
    }
    return null;
  };

  const validateFormData = ({ cupo, tickets, participantes }) => {
    if (tickets.length === 0) {
      return 'Debes registrar al menos un ticket.';
    }

    if (tickets.some((ticket) => ticket.precio <= 0)) {
      return 'Cada ticket debe tener un precio mayor a 0.';
    }

    if (sumTicketQuantity(tickets) > cupo) {
      return 'La cantidad total de tickets no puede exceder el cupo del evento.';
    }

    const duplicateTicketType = findDuplicate(tickets.map((ticket) => ticket.tipo));
    if (duplicateTicketType) {
      return 'Los tipos de ticket no deben repetirse dentro del mismo evento.';
    }

    const validTicketTypes = new Set(
      tickets.map((ticket) => ticket.tipo.trim().toLowerCase()),
    );

    for (const participante of participantes) {
      const compras = participante.ticket_compras || [];

      if (compras.length === 0) {
        return 'Cada participante debe registrar al menos una compra.';
      }

      if (compras.some((compra) => compra.precio_unitario <= 0)) {
        return 'Cada compra debe tener un precio unitario mayor a 0.';
      }

      if (compras.some((compra) => compra.cantidad <= 0)) {
        return 'Cada compra debe tener una cantidad mayor a 0.';
      }

      const duplicatePurchaseType = findDuplicate(
        compras.map((compra) => compra.ticket_tipo),
      );
      if (duplicatePurchaseType) {
        return `El participante ${participante.nombre} no debe repetir el mismo tipo de ticket.`;
      }

      for (const compra of compras) {
        if (!validTicketTypes.has(compra.ticket_tipo.trim().toLowerCase())) {
          return `La compra de ${participante.nombre} debe usar un tipo de ticket existente en el evento.`;
        }
      }
    }

    return null;
  };

  const toDatetimeLocalValue = (iso) => {
    const date = new Date(iso);
    const pad = (value) => String(value).padStart(2, '0');
    return [
      date.getFullYear(),
      pad(date.getMonth() + 1),
      pad(date.getDate()),
    ].join('-') + `T${pad(date.getHours())}:${pad(date.getMinutes())}`;
  };

  const fillForm = (evento) => {
    document.getElementById('titulo').value = evento.titulo || '';
    document.getElementById('descripcion').value = evento.descripcion || '';
    document.getElementById('fecha').value = toDatetimeLocalValue(evento.fecha);
    document.getElementById('cupo').value = String(evento.cupo || '');
    document.getElementById('lugar').value = evento.lugar || '';
    document.getElementById('organizador').value = evento.organizador || '';
    document.getElementById('ubicacion').value = evento.ubicacion || '';
    document.getElementById('categoria').value = evento.categoria || '';
    document.getElementById('imagen_url').value = evento.imagen_url || '';
    document.getElementById('contacto_email').value = evento.contacto_email || '';
    document.getElementById('contacto_telefono').value = evento.contacto_telefono || '';
    renderTickets(evento.tickets || []);
    renderParticipantes(evento.participantes || []);
  };

  addTicketBtn.addEventListener('click', () => {
    appendTicketRow();
    const lastTicketType = ticketsList.querySelector(
      '.ticket-row:last-child .ticket-tipo',
    );
    lastTicketType?.focus();
  });

  addParticipanteBtn.addEventListener('click', () => {
    appendParticipanteCard();
    const lastParticipanteName = participantesList.querySelector(
      '.participante-card:last-child .participante-nombre',
    );
    lastParticipanteName?.focus();
  });

  ticketsList.addEventListener('click', (event) => {
    const removeBtn = event.target.closest('.btn-remove-ticket');
    if (!removeBtn || removeBtn.disabled) return;

    removeBtn.closest('.ticket-row')?.remove();
    syncTicketRemoveButtons();
    syncCompraTypeOptions();
  });

  ticketsList.addEventListener('change', (event) => {
    if (!event.target.classList.contains('ticket-tipo')) return;
    syncCompraTypeOptions();
  });

  participantesList.addEventListener('click', (event) => {
    const removeParticipantBtn = event.target.closest('.btn-remove-participante');
    if (removeParticipantBtn) {
      removeParticipantBtn.closest('.participante-card')?.remove();
      return;
    }

    const addCompraBtn = event.target.closest('.btn-add-compra');
    if (addCompraBtn) {
      const participantCard = addCompraBtn.closest('.participante-card');
      const comprasList = participantCard.querySelector('.compras-list');
      appendCompraRow(comprasList);
      syncCompraRemoveButtons(participantCard);
      updateParticipanteTotal(participantCard);
      const lastCompraType = comprasList.querySelector(
        '.compra-row:last-child .compra-ticket-tipo',
      );
      lastCompraType?.focus();
      return;
    }

    const removeCompraBtn = event.target.closest('.btn-remove-compra');
    if (!removeCompraBtn || removeCompraBtn.disabled) return;

    const participantCard = removeCompraBtn.closest('.participante-card');
    removeCompraBtn.closest('.compra-row')?.remove();
    syncCompraRemoveButtons(participantCard);
    updateParticipanteTotal(participantCard);
  });

  participantesList.addEventListener('change', (event) => {
    const participantCard = event.target.closest('.participante-card');
    if (!participantCard) return;

    if (event.target.classList.contains('compra-ticket-tipo')) {
      const matchedPrice = findTicketPrice(event.target.value);
      const priceInput = event.target
        .closest('.compra-row')
        .querySelector('.compra-precio-unitario');
      if (matchedPrice !== null) {
        priceInput.value = String(matchedPrice);
      }
    }

    updateParticipanteTotal(participantCard);
  });

  participantesList.addEventListener('input', (event) => {
    const participantCard = event.target.closest('.participante-card');
    if (!participantCard) return;
    updateParticipanteTotal(participantCard);
  });

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    clearMessage();

    if (!form.reportValidity()) return;
    if (mode === 'edit' && !state.eventId) return;

    const formData = new FormData(form);
    const cupo = parseInt(String(formData.get('cupo')), 10);
    const tickets = readTickets();
    const participantes = readParticipantes();
    const validationError = validateFormData({
      cupo,
      tickets,
      participantes,
    });

    if (validationError) {
      showMessage('error', validationError);
      return;
    }

    const data = Object.fromEntries(formData.entries());
    data.cupo = cupo;
    data.fecha = new Date(String(data.fecha)).toISOString();
    data.tickets = tickets;
    data.participantes = participantes;

    try {
      await saveEvent({ eventId: state.eventId, data });
      showMessage(
        'success',
        mode === 'edit'
          ? '✓ Evento actualizado. Redirigiendo...'
          : '✓ Evento creado. Redirigiendo...',
      );
      setTimeout(() => {
        window.location.href = redirectTo;
      }, 800);
    } catch (error) {
      showMessage('error', `Error: ${error.message}`);
    }
  });

  renderTickets();
  renderParticipantes();

  if (mode === 'edit') {
    submitBtn.disabled = true;

    const params = new URLSearchParams(window.location.search);
    state.eventId = params.get('id') || '';

    if (!state.eventId) {
      loadState.textContent = 'Falta el id del evento para editar.';
      showMessage('error', 'No se encontró el identificador del evento.');
      addTicketBtn.disabled = true;
      addParticipanteBtn.disabled = true;
      return;
    }

    loadEvent(state.eventId)
      .then((evento) => {
        fillForm(evento);
        submitBtn.disabled = false;
        loadState.textContent = 'Editando evento, tickets y participantes.';
      })
      .catch((error) => {
        loadState.textContent = 'No se pudo cargar el evento.';
        showMessage('error', `Error al cargar el evento: ${error.message}`);
        addTicketBtn.disabled = true;
        addParticipanteBtn.disabled = true;
      });
    return;
  }

  if (loadState) {
    loadState.textContent = 'Listo para registrar el evento.';
  }
  submitBtn.disabled = false;
}
