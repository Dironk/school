<template>
  <!-- 路由出口：所有页面都会渲染到这里 -->
  <div id="app">
    <router-view />
  </div>
</template>

<script setup lang="ts">
// 空的 script 部分，仅保留基础语法
import { RouterView } from 'vue-router';
</script>

<style>
/* 全局样式，确保无语法错误 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
  width: 100%;
  height: 100vh;
}
</style>