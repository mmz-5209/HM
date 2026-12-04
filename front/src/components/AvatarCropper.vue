<template>
  <el-dialog
    v-model="dialogVisible"
    title="调整头像"
    width="420px"
    :close-on-click-modal="false"
    @closed="destroyCropper"
    @opened="onOpened"
  >
    <div class="cropper-wrap">
      <img ref="imgRef" :src="imageUrl" alt="待裁剪头像" />
    </div>
    <template #footer>
      <el-button @click="cancel">取消</el-button>
      <el-button type="primary" @click="confirm">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, computed, nextTick, onBeforeUnmount } from 'vue'
import Cropper from 'cropperjs'
import 'cropperjs/dist/cropper.css'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  imageUrl: { type: String, default: '' }
})
const emit = defineEmits(['update:modelValue', 'confirm'])

// 弹窗可见性直接双向绑定父级 modelValue，避免内部复制值不同步
const dialogVisible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

const imgRef = ref(null)
let cropper = null

// 弹窗完全打开（动画结束、可见）后再初始化，避免容器/图片尺寸未就绪导致裁剪框偏小
const onOpened = () => {
  nextTick(() => initCropper())
}

const initCropper = () => {
  if (!imgRef.value) return
  destroyCropper()
  const img = imgRef.value
  const start = () => {
    try {
      cropper = new Cropper(img, {
        aspectRatio: 1, // 方形头像
        viewMode: 2, // cover 填充，图片铺满裁剪区
        dragMode: 'move',
        autoCropArea: 1, // 裁剪框占满可视区域
        movable: true,
        zoomable: true,
        rotatable: false,
        scalable: false,
        guides: false,
        cropBoxMovable: false,
        cropBoxResizable: false,
        background: false,
        center: true
      })
    } catch (err) {
      console.error('头像裁剪组件初始化失败：', err)
    }
  }
  if (img.complete) {
    start()
  } else {
    img.onload = start
  }
}

const destroyCropper = () => {
  if (cropper) {
    cropper.destroy()
    cropper = null
  }
}

const cancel = () => {
  dialogVisible.value = false
}

const confirm = () => {
  if (!cropper) {
    console.warn('裁剪实例尚未就绪，请稍候再试')
    return
  }
  const canvas = cropper.getCroppedCanvas({
    width: 256,
    height: 256,
    imageSmoothingEnabled: true,
    imageSmoothingQuality: 'high'
  })
  if (!canvas) return
  canvas.toBlob((blob) => {
    if (blob) emit('confirm', blob)
  }, 'image/png')
}

onBeforeUnmount(destroyCropper)
</script>

<style scoped>
.cropper-wrap {
  position: relative;
  width: 100%;
  height: 340px;
  background: #f3f5f8;
  border-radius: 8px;
  overflow: hidden;
}
.cropper-wrap img {
  display: block;
  width: 100%;
  height: 100%;
}
</style>
