export const storage = {
  set(key, value) {
    localStorage.setItem(key, JSON.stringify(value));
  },

  get(key) {
    const item = localStorage.getItem(key);

    if (!item || item === 'undefined') {
      return null;
    }

    try {
      return JSON.parse(item);
    } catch (e) {
      console.warn('Storage parse error:', e);
      return null;
    }
  },

  remove(key) {
    localStorage.removeItem(key);
  },

  clear() {
    localStorage.clear();
  }
};