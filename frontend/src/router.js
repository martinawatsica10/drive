import { createRouter, createWebHistory } from "vue-router"
import store from "./store"
import { createResource } from "frappe-ui"
import Dummy from "@/pages/Dummy.vue"
import { getTeams, translate } from "@/resources/files"

function clearStore() {
  store.commit("setActiveEntity", null)
}

const manageBreadcrumbs = (to) => {
  if (
    store.state.breadcrumbs[store.state.breadcrumbs.length - 1]?.name !==
    to.params.entityName
  ) {
    store.state.breadcrumbs.splice(1)
    store.state.breadcrumbs.push({ loading: true })
  }
}
async function setRootBreadCrumb(to) {
  if (store.getters.isLoggedIn) {
    document.title = __(to.name)
    if (to.name !== "Team")
      store.commit("setBreadcrumbs", [
        { label: __(to.name), name: to.name, route: to.path },
      ])
  }
}

const routes = [
  {
    path: "/signup",
    name: "Signup",
    component: () => import("@/pages/LoginSignup.vue"),
    beforeEnter: () => {
      if (store.getters.isLoggedIn) return "/"
    },
    meta: { allowGuest: true },
  },
  {
    path: "/login",
    name: "Login",
    component: () => import("@/pages/LoginSignup.vue"),
    beforeEnter: () => {
      if (store.getters.isLoggedIn) return "/"
    },
    meta: { allowGuest: true },
  },
  {
    path: "/setup",
    name: "Setup",
    component: () => import("@/pages/Setup.vue"),
  },
  {
    path: "/",
    name: "Home",
    component: () => import("@/pages/Personal.vue"),
    beforeEnter: [setRootBreadCrumb],
    props: true,
  },
  {
    path: "/inbox",
    name: "Inbox",
    // Load a skeleton template directly?
    component: () => import("@/pages/Notifications.vue"),
    beforeEnter: [setRootBreadCrumb],
  },
  {
    path: "/teams",
    name: "Teams",
    component: () => import("@/pages/Teams.vue"),
  },
  {
    path: "/shared",
    name: "Shared",
    component: () => import("@/pages/Shared.vue"),
    beforeEnter: [setRootBreadCrumb],
    meta: { allowGuest: true },
  },
  {
    path: "/recents",
    name: "Recents",
    component: () => import("@/pages/Recents.vue"),
    beforeEnter: [setRootBreadCrumb],
  },
  {
    path: "/favourites",
    name: "Favourites",
    component: () => import("@/pages/Favourites.vue"),
    beforeEnter: [setRootBreadCrumb],
  },
  {
    path: "/documents",
    name: "Documents",
    component: () => import("@/pages/Documents.vue"),
    beforeEnter: [setRootBreadCrumb],
  },
  {
    path: "/presentations",
    name: "Slides",
    component: () => import("@/pages/Slides.vue"),
    beforeEnter: [setRootBreadCrumb],
  },
  {
    path: "/trash",
    name: "Trash",
    component: () => import("@/pages/Trash.vue"),
    beforeEnter: [setRootBreadCrumb],
  },
  {
    path: "/cases",
    name: "Cases",
    component: () => import("@drive-intelligence/pages/CaseListPage.vue"),
    beforeEnter: [setRootBreadCrumb],
  },
  {
    path: "/cases/:caseId",
    component: () => import("@drive-intelligence/layouts/CaseLayout.vue"),
    beforeEnter: [setRootBreadCrumb],
    props: true,
    meta: { caseWorkspace: true },
    children: [
      {
        path: "",
        name: "CaseDetail",
        redirect: (to) => {
          const tab = typeof to.query.tab === "string" ? to.query.tab : ""
          const legacy = {
            files: "CaseOverview",
            search: "CaseSearch",
            custodians: "CaseCustodians",
            identities: "CaseIdentities",
            visualizations: "CaseVisualizations",
            review: "CaseReview",
            chat: "CaseChat",
            assist: "CaseAssist",
            production: "CaseProduction",
            audit: "CaseAudit",
          }
          return {
            name: legacy[tab] || "CaseOverview",
            params: to.params,
            query: {},
          }
        },
      },
      {
        path: "overview",
        name: "CaseOverview",
        component: () =>
          import("@drive-intelligence/pages/case/CaseOverviewPage.vue"),
        props: true,
      },
      {
        path: "search",
        name: "CaseSearch",
        component: () =>
          import("@drive-intelligence/pages/case/CaseSearchPage.vue"),
        props: true,
      },
      {
        path: "custodians",
        name: "CaseCustodians",
        component: () =>
          import("@drive-intelligence/pages/case/CaseCustodiansPage.vue"),
        props: true,
      },
      {
        path: "identities",
        name: "CaseIdentities",
        component: () =>
          import("@drive-intelligence/pages/case/CaseIdentitiesPage.vue"),
        props: true,
      },
      {
        path: "visualizations",
        name: "CaseVisualizations",
        component: () =>
          import("@drive-intelligence/pages/case/CaseVisualizationsPage.vue"),
        props: true,
      },
      {
        path: "review",
        name: "CaseReview",
        component: () =>
          import("@drive-intelligence/pages/case/CaseReviewPage.vue"),
        props: true,
      },
      {
        path: "chat",
        name: "CaseChat",
        component: () =>
          import("@drive-intelligence/pages/case/CaseChatPage.vue"),
        props: true,
      },
      {
        path: "assist",
        name: "CaseAssist",
        component: () =>
          import("@drive-intelligence/pages/case/CaseAssistPage.vue"),
        props: true,
      },
      {
        path: "production",
        name: "CaseProduction",
        component: () =>
          import("@drive-intelligence/pages/case/CaseProductionPage.vue"),
        props: true,
      },
      {
        path: "audit",
        name: "CaseAudit",
        component: () =>
          import("@drive-intelligence/pages/case/CaseAuditPage.vue"),
        props: true,
      },
    ],
  },
  {
    path: "/transfer",
    name: "Transfer",
    component: () => import("@/pages/QuickShare.vue"),
    beforeEnter: [setRootBreadCrumb],
  },
  {
    path: "/g/:entityName/",
    component: Dummy,
    beforeEnter: async (to) => {
      const entity = createResource({
        url: "/api/method/drive.api.files.get_entity_type",
        method: "GET",
        params: {
          entity_name: to.params.entityName,
        },
      })
      await entity.fetch()
      const letter = {
        folder: "d",
        document: "w",
        file: "f",
      }[entity.data.type]
      return {
        path: `/${letter}/${entity.data.name}`,
      }
    },
  },
  {
    path: "/t/:team/",
    name: "Team",
    component: () => import("@/pages/Team.vue"),
    beforeEnter: [setRootBreadCrumb],
    props: true,
  },
  {
    path: "/f/:entityName/:slug?",
    name: "File",
    component: () => import("@/pages/File.vue"),
    meta: { allowGuest: true, filePage: true },
    beforeEnter: [manageBreadcrumbs],
    props: true,
  },
  {
    path: "/d/:entityName/:slug?",
    name: "Folder",
    component: () => import("@/pages/Folder.vue"),
    meta: { allowGuest: true },
    beforeEnter: [manageBreadcrumbs],
    props: true,
  },
  {
    path: "/w/:entityName/:slug?",
    name: "Document",
    meta: { documentPage: true, allowGuest: true },
    component: () => import("@/pages/Document.vue"),
    props: true,
    beforeEnter: [manageBreadcrumbs],
  },
  // old redirects
  {
    path: "/folder/:entityName",
    component: () => null,
    beforeEnter: async (to) => {
      await getTeams.fetch()
      await translate.fetch()
      return {
        name: "Folder",
        params: {
          entityName:
            translate.data[to.params.entityName] || to.params.entityName,
        },
      }
    },
  },
  {
    path: "/document/:entityName",
    component: () => null,
    beforeEnter: async (to) => {
      await getTeams.fetch()
      await translate.fetch()
      return {
        name: "Document",
        params: {
          entityName:
            translate.data[to.params.entityName] || to.params.entityName,
        },
      }
    },
  },
  {
    path: "/file/:entityName",
    component: () => null,
    beforeEnter: async (to) => {
      await getTeams.fetch()
      await translate.fetch()
      return {
        name: "File",
        params: {
          entityName:
            translate.data[to.params.entityName] || to.params.entityName,
        },
      }
    },
  },
  {
    path: "/t/:team/:letter/:entityName/:slug?",
    component: Dummy,
    beforeEnter: async (to) => {
      return {
        path: `/g/${to.params.entityName}`,
      }
    },
  },
]

let router = createRouter({
  history: createWebHistory("/drive"),
  routes,
})

router.beforeEach(async (to, from, next) => {
  if (!store.getters.isLoggedIn && !to.meta.allowGuest) {
    next("/login?redirect-to=/drive" + to.path)
  } else {
    if (to.params.team) localStorage.setItem("recentTeam", to.params.team)
    clearStore()
    next()
  }
})

router.afterEach((to) => {
  sessionStorage.setItem("currentRoute", to.href)
})

export default router
