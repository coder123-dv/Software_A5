<template>
  <div class="page-2d-digital">
    <div id="avatar-box">
      <!-- 使用 :src 动态绑定变量，而不是字符串 "@" 路径 -->
      <img id="avatar-img" :src="defaultAvatarImg" alt="数字人">
    </div>
    <div class="chat-area">
      <input v-model="msg" placeholder="输入问题和数字人对话" @keyup.enter="sendMsg" />
      <button @click="sendMsg">发送</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
// 1. 所有 import 必须写在 <script setup> 内部！
// 2. 这些 import 会返回 Vite 处理后的图片 URL（绝对路径或 base64）
import avatarClose from '@/assets/avatar/avatar_close.png'
import avatarA from '@/assets/avatar/avatar_a.png'
import avatarI from '@/assets/avatar/avatar_i.png'
import avatarO from '@/assets/avatar/avatar_o.png'
import avatarE from '@/assets/avatar/avatar_e.png'

// 定义默认的闭嘴图片，用于模板中的初始显示
const defaultAvatarImg = avatarClose

const msg = ref('')
const API_URL = "http://127.0.0.1:8000/api/chat"

// 口型映射：后端返回的 viseme 名称 -> 对应图片（使用 import 导入的变量）
const visemeToImg = {
  "sil": avatarClose,
  "pp": avatarClose,
  "aa": avatarA,
  "ih": avatarI,
  "oh": avatarO,
  "ou": avatarO,
  "ss": avatarE,
  "ch": avatarE
}

// 运行时状态变量
let visemeList = []
let speechStart = 0
let isPlaying = false
let updateTimer = null
let avatarImg = null

// 重置为闭嘴状态
const resetMouth = () => {
  if (!avatarImg) return
  // 关键：使用 import 的变量，而不是字符串
  avatarImg.src = avatarClose
  isPlaying = false
  if (updateTimer) {
    clearInterval(updateTimer)
    updateTimer = null
  }
}


// // 根据当前时间更新嘴型
// const updateMouth = () => {
//   if (!isPlaying || visemeList.length === 0 || !avatarImg) return
  
//   const currentTime = (performance.now() - speechStart) / 1000
//   // 关键修正：初始值必须用 import 的变量，而不是字符串 "@/..."
//   let currentImg = avatarClose 
  
//   // 遍历 viseme 列表，找到当前时间点对应的口型
//   for (const item of visemeList) {
//     if (currentTime >= item.time) {
//       // 如果找到了对应的图片就用它，否则用闭嘴图
//       currentImg = visemeToImg[item.viseme] || avatarClose
//     }
//   }
    const updateMouth = () => {
  // 如果未播放或无数据，或img不存在，直接返回（不改变图片）
  if (!isPlaying || visemeList.length === 0 || !avatarImg) return

  const currentTime = (performance.now() - speechStart) / 1000
  let currentImg = avatarClose // 默认闭嘴
  let found = false

  // 从前往后遍历，找到最后一个时间 <= currentTime 的 viseme
  for (const item of visemeList) {
    if (currentTime >= item.time) {
      currentImg = visemeToImg[item.viseme] || avatarClose
      found = true
    }
  }

  // 如果找到了匹配的，就更新图片；否则保持闭嘴（刚启动时可能没有匹配）
  if (found) {
    avatarImg.src = currentImg
  }
  // 注意：即使 currentTime 已经超过最后一个 viseme 的时间，
  // found 仍为 true（因为最后一个项满足条件），会保持最后一个口型，
  // 不会主动切换成闭嘴，闭嘴留给 onend 处理。
}
      
  // 更新图片
  // avatarImg.src = currentImg


// 开始语音播报和口型动画
const playSpeech = (text, visemeData) => {
  resetMouth()
  // 取消正在播放的语音
  window.speechSynthesis.cancel()
  
  visemeList = visemeData || [] // 防止传 null
  speechStart = performance.now()
  isPlaying = true
  
  // 每 30ms 更新一次口型（大约 33fps）
  updateTimer = setInterval(updateMouth, 30)
  
  const utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = "zh-CN"
  utterance.rate = 1.0
  // const totalVisemeTime = visemeList[visemeList.length - 1].time * 1000
  // // 兜底定时器：时间轴走完后再延迟0.3秒再闭嘴
  // const safeStopTimer = setTimeout(()=>{
  //   resetMouth()
  // }, totalVisemeTime + 300)
  utterance.onend = () => resetMouth()
  window.speechSynthesis.speak(utterance)
}

// 发送消息
const sendMsg = async () => {
  const text = msg.value.trim()
  if (!text) return
  msg.value = ""
  
  try {
    const res = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text })
    })
    const data = await res.json()
    // 确保后端返回了 reply 和 viseme_timeline
    if (data.reply) {
      playSpeech(data.reply, data.viseme_timeline)
    } else {
      alert("后端返回的数据异常，请检查后端日志")
    }
  } catch (err) {
    console.error("请求失败", err)
    alert("后端未启动，请运行 uvicorn 启动后端服务")
  }
}

// 组件挂载时获取 img DOM 元素
onMounted(() => {
  avatarImg = document.getElementById('avatar-img')
})

// 组件卸载时清理定时器和语音
onUnmounted(() => {
  if (updateTimer) clearInterval(updateTimer)
  window.speechSynthesis.cancel()
})
</script>

<style scoped>
.page-2d-digital {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 40px;
  background: #f0f2f5;
  min-height: 100vh;
}
#avatar-box {
  width: 400px;
  height: 600px;
  margin-bottom: 30px;
  /* 增加背景，防止加载时空白 */
  background: #e8edf3;
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}
#avatar-img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}
.chat-area {
  display: flex;
  gap: 10px;
  width: 420px;
}
input {
  flex: 1;
  padding: 12px 16px;
  font-size: 16px;
  border: 1px solid #d9d9d9;
  border-radius: 8px;
  outline: none;
  transition: border-color 0.3s;
}
input:focus {
  border-color: #1677ff;
  box-shadow: 0 0 0 2px rgba(22, 119, 255, 0.2);
}
button {
  padding: 12px 24px;
  font-size: 16px;
  cursor: pointer;
  background: #1677ff;
  color: #fff;
  border: none;
  border-radius: 8px;
  transition: background 0.2s;
}
button:hover {
  background: #0958d9;
}
button:active {
  background: #003eb3;
}
</style> 