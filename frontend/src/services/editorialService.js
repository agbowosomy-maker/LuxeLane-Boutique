import api from "./api";

const editorialService = {
  getCategories: async () => {
    const response = await api.get("/editorial/categories/");
    return response.data;
  },

  getPosts: async (params = {}) => {
    const response = await api.get("/editorial/posts/", {
      params,
    });

    return response.data;
  },

  getPost: async (slug) => {
    const response = await api.get(
      `/editorial/posts/${slug}/`
    );

    return response.data;
  },

  getFAQs: async (group = "") => {
    const response = await api.get("/editorial/faqs/", {
      params: group ? { group } : {},
    });

    return response.data;
  },
};

export default editorialService;